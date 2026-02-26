# # src/api/video.py
# from fastapi import APIRouter, Depends, HTTPException, status, Body
# from typing import List, Optional,Dict
# from uuid import UUID
# from pydantic import BaseModel

# from src.schemas.video_embedding import VideoEmbeddingRead
# from src.schemas.chunk import ChunkEmbeddingRead
# from src.services.video_embedding_service import VideoEmbeddingService
# from src.api.dependencies.auth import get_current_user
# from src.api.dependencies.db import get_chosen_db as get_db_session
# from src.models.register import User
# from sqlalchemy.ext.asyncio import AsyncSession
# from src.services.auth_service import get_current_user, User 

# router = APIRouter(prefix="/videos", tags=["videos"])


# class VideoProcessRequest(BaseModel):
#     url: str
#     language: str = "en"  # optional, default English
#     chunk_size_tokens: int = 512  # optional


# class QuestionRequest(BaseModel):
#     question: str
#     max_chunks: int = 5  # how many top chunks to include in context


# # Dependency
# async def get_video_service(db: AsyncSession = Depends(get_db_session)):
#     return VideoEmbeddingService(db)


# # ────────────────────────────────────────────────
# # 1. Process video URL → extract, embed, save
# # ────────────────────────────────────────────────
# @router.post(
#     "/process",
#     response_model=VideoEmbeddingRead,
#     status_code=status.HTTP_201_CREATED,
#     summary="Process YouTube URL: extract metadata/transcript, embed, save to DB",
# )
# async def process_video(
#     request: VideoProcessRequest,
#     current_user: User = Depends(get_current_user),
#     service: VideoEmbeddingService = Depends(get_video_service),
# ):
#     """
#     - Extracts title/author/transcript from YouTube URL
#     - Chunks transcript
#     - Generates embeddings per chunk + average
#     - Saves to video_embeddings + video_chunks tables
#     - Returns the saved record
#     """
#     try:
#         saved_embedding = await service.process_and_embed_video(
#             url=request.url,
#             user_id=current_user.id,
#             language=request.language,
#             chunk_size_tokens=request.chunk_size_tokens,
#         )
#         return saved_embedding
#     except ValueError as e:
#         import traceback
#         traceback.print_exc()  
#         raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
#     except Exception as e:
#         import traceback
#         traceback.print_exc()  
#         raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"Processing failed: {str(e)}")


# # ────────────────────────────────────────────────
# # 2. Ask question about a specific video embedding
# # ────────────────────────────────────────────────

# @router.post(
#     "/{video_id}/ask",
#     response_model=Dict[str, str],
#     summary="Ask a question about a saved video embedding using LLM + RAG",
# )
# async def answer_question(
#     video_id: UUID,
#     request: QuestionRequest = Body(...),
#     current_user: User = Depends(get_current_user),
#     service: VideoEmbeddingService = Depends(),
# ) -> Dict[str, str]:
#     """
#     - Loads video embedding + chunks from DB (checks user ownership)
#     - Finds top relevant chunks via vector similarity search
#     - Builds context from relevant chunks
#     - Queries LLM (Groq) for answer
#     """
#     try:
#         result = await service.answer_question(
#             video_id=video_id,
#             user_id=current_user.id,  # جلب user_id من التوكن مباشرة
#             question=request.question,
#             max_chunks=request.max_chunks,
#         )
#         return result

#     except ValueError as e:
#         raise HTTPException(status.HTTP_404_NOT_FOUND, str(e))
#     except Exception as e:
#         raise HTTPException(
#             status.HTTP_500_INTERNAL_SERVER_ERROR,
#             f"Query failed: {str(e)}"
#         )


# src/api/video.py
from fastapi import APIRouter, Depends, HTTPException, status, Body
from typing import Dict
from uuid import UUID
from pydantic import BaseModel

from src.schemas.video_embedding import VideoEmbeddingRead
from src.schemas.qanda import QuestionRequest, QuestionResponse
from src.schemas.register import UserOut
from src.services.video_embedding_service import VideoEmbeddingService
from src.api.dependencies.auth import get_current_user
from src.api.dependencies.db import get_chosen_db as get_db_session
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/videos", tags=["videos"])

# ────────────────────────────────────────────────
# Request Schemas
# ────────────────────────────────────────────────
class VideoProcessRequest(BaseModel):
    url: str
    language: str = "en"
    chunk_size_tokens: int = 512

# ────────────────────────────────────────────────
# Dependencies
# ────────────────────────────────────────────────
async def get_video_service(db: AsyncSession = Depends(get_db_session)):
    return VideoEmbeddingService(db)

# ────────────────────────────────────────────────
# 1. Process video URL → extract, embed, save
# ────────────────────────────────────────────────
@router.post(
    "/process",
    response_model=VideoEmbeddingRead,
    status_code=status.HTTP_201_CREATED,
    summary="Process YouTube URL: extract metadata/transcript, embed, save to DB",
)
async def process_video(
    request: VideoProcessRequest,
    current_user: UserOut = Depends(get_current_user),
    service: VideoEmbeddingService = Depends(get_video_service),
):
    try:
        saved_embedding = await service.process_and_embed_video(
            url=request.url,
            user_id=current_user.id,
            language=request.language,
            chunk_size_tokens=request.chunk_size_tokens,
        )
        return saved_embedding
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Processing failed: {str(e)}")

# ────────────────────────────────────────────────
# 2. Ask question about a specific video embedding
# ────────────────────────────────────────────────
@router.post(
    "/{video_id}/ask",
    response_model=QuestionResponse,
    summary="Ask a question about a saved video embedding using LLM + RAG",
)
async def answer_question(
    video_id: UUID,
    request: QuestionRequest = Body(...),
    current_user: UserOut = Depends(get_current_user),
    service: VideoEmbeddingService = Depends(get_video_service),
) -> QuestionResponse:
    try:
        result = await service.answer_question(
            video_id=video_id,
            user_id=current_user.id,
            question=request.question,
            max_chunks=request.max_chunks,
        )
        # Wrap answer in QuestionResponse
        return QuestionResponse(answer=result["answer"])
    except ValueError as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Query failed: {str(e)}")