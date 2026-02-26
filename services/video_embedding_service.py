
# import re
# from typing import List, Dict, Optional
# from uuid import UUID
# import asyncio

# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession
# from pgvector.sqlalchemy import Vector
# from youtube_transcript_api import (
#     YouTubeTranscriptApi,
#     NoTranscriptFound,
#     TranscriptsDisabled
# )
# from pytubefix import YouTube

# from src.LLM_Clients.embedding_factory import get_embedding_client
# from src.LLM_Clients.embedding_base import EmbeddingInput
# from src.LLM_Clients.factory import get_llm_client
# from src.models.video_embedding import VideoEmbedding
# from src.models.video_chunk import VideoChunk
# from src.schemas.video_embedding import VideoEmbeddingRead, ChunkEmbeddingRead
# from sqlalchemy import select
# from sqlalchemy.exc import IntegrityError
# from sqlalchemy.orm import selectinload

# class VideoEmbeddingService:
#     def __init__(self, db: AsyncSession):
#         self.db = db

#     async def process_and_embed_video(
#         self,
#         url: str,
#         user_id: UUID,
#         language: str = "en",
#         chunk_size_tokens: int = 512,
#         ) ->     VideoEmbeddingRead:
#         video_id = self._extract_video_id(url)
#         if not video_id:
#             raise ValueError("Invalid YouTube URL")

#         metadata = self._get_video_metadata(video_id)
#         transcript_segments = self._get_transcript(video_id, language)
#         if not transcript_segments:
#             raise ValueError("No captions/transcript available for this video")

#         chunks = self._chunk_transcript(transcript_segments, max_tokens=chunk_size_tokens)
#         texts = [c["text"] for c in chunks]

#         embeddings = await self._generate_embeddings(texts)

#         for i, chunk in enumerate(chunks):
#             chunk["embedding"] = embeddings[i]

#         avg_emb = self._average_embedding(embeddings) if embeddings else None

#         # تحقق من وجود الفيديو مسبقًا لتجنب duplicate key
#         stmt = select(VideoEmbedding).where(VideoEmbedding.user_id == user_id, VideoEmbedding.url == url)
#         existing = (await self.db.execute(stmt)).scalars().first()
#         if existing:
#             video_embedding = existing
#         else:
#             video_embedding = VideoEmbedding(
#                 user_id=user_id,
#                 url=url,
#                 title=metadata["title"],
#                 author=metadata["author"],
#                 avg_embedding=avg_emb,
#             )
#             self.db.add(video_embedding)
#             try:
#                 await self.db.flush()  # get ID
#             except IntegrityError:
#                 await self.db.rollback()
#                 video_embedding = (await self.db.execute(stmt)).scalars().first()

#             for chunk in chunks:
#                 video_chunk = VideoChunk(
#                     video_embedding_id=video_embedding.id,
#                     text=chunk["text"],
#                     start_time=chunk["start_time"],
#                     end_time=chunk["end_time"],
#                     embedding=chunk["embedding"],
#                 )
#                 self.db.add(video_chunk)

#             await self.db.commit()

#         # استرجاع الفيديو مع chunks لتجنب MissingGreenlet
#         stmt_full = select(VideoEmbedding).where(VideoEmbedding.id == video_embedding.id).options(
#             selectinload(VideoEmbedding.chunks)
#         )
#         result = await self.db.execute(stmt_full)
#         video_embedding_full = result.scalars().first()

#         # بناء الـ Pydantic schema يدويًا
#         read_model = VideoEmbeddingRead(
#             id=str(video_embedding_full.id),
#             user_id=str(video_embedding_full.user_id),
#             url=video_embedding_full.url,
#             title=video_embedding_full.title,
#             author=video_embedding_full.author,
#             avg_embedding=video_embedding_full.avg_embedding,
#             created_at=video_embedding_full.created_at,
#             updated_at=video_embedding_full.updated_at,
#             chunks=[
#                 ChunkEmbeddingRead(
#                     text=c.text,
#                     start_time=c.start_time,
#                     end_time=c.end_time,
#                     embedding=c.embedding
#                 ) for c in video_embedding_full.chunks
#             ]
#         )

#         return read_model

#     async def answer_question(
#         self,
#         video_id: UUID,
#         user_id: UUID,
#         question: str,
#         max_chunks: int = 5,
#     ) -> Dict[str, str]:
#         stmt = select(VideoEmbedding).where(
#             VideoEmbedding.id == video_id,
#             VideoEmbedding.user_id == user_id,
#         )
#         video = (await self.db.execute(stmt)).scalars().first()
#         if not video:
#             raise ValueError("Video not found or not owned by user")

#         # Embed question
#         question_emb = (await self._generate_embeddings([question]))[0]

#         # Retrieve top chunks via cosine similarity
#         stmt_chunks = (
#             select(VideoChunk)
#             .where(VideoChunk.video_embedding_id == video_id)
#             .order_by(VideoChunk.embedding.cosine_distance(question_emb))
#             .limit(max_chunks)
#         )
#         relevant_chunks = (await self.db.execute(stmt_chunks)).scalars().all()

#         context = "\n\n".join(
#             f"Chunk from {chunk.start_time}-{chunk.end_time}: {chunk.text}"
#             for chunk in relevant_chunks
#         )

#         client = get_llm_client("groq")
#         prompt = f"""
# Answer the question based ONLY on the following video transcript context.
# Video: {video.title} by {video.author}

# Context:
# {context}

# Question: {question}

# Be concise, accurate, and quote the transcript where relevant.
# """
#         messages = [{"role": "user", "content": prompt}]
#         response = await client.chat_completion(
#             messages=messages,
#             model="mixtral-8x7b-32768",
#             temperature=0.5,
#             max_tokens=800,
#         )

#         return {"answer": response.content}

#     # ── Helpers ──
#     def _extract_video_id(self, url: str) -> Optional[str]:
#         match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
#         return match.group(1) if match else None

#     def _get_video_metadata(self, video_id: str) -> Dict[str, str]:
#         yt = YouTube(f"https://www.youtube.com/watch?v={video_id}")
#         return {"title": yt.title, "author": yt.author}

#     def _get_transcript(self, video_id: str, lang: str) -> Optional[List[Dict]]:
#         try:
#             yt_api = YouTubeTranscriptApi()

#             # Fetch transcript for requested language
#             transcript_data = yt_api.fetch(video_id, languages=[lang]).to_raw_data()

#             # Convert to segments
#             segments = []
#             for seg in transcript_data:
#                 segments.append({
#                     "text": seg["text"],
#                     "start": seg["start"],
#                     "duration": seg["duration"],
#                 })
#             return segments

#         except (TranscriptsDisabled, NoTranscriptFound):
#             return None

#     def _chunk_transcript(self, segments: List[Dict], max_tokens: int = 512, overlap: int = 100) -> List[Dict]:
#         chunks = []
#         current_chunk = ""
#         current_tokens = 0
#         chunk_start = None

#         for seg in segments:
#             text = seg["text"].strip()
#             if not text:
#                 continue
#             seg_tokens = len(text.split()) * 1.3
#             if current_tokens + seg_tokens > max_tokens and current_chunk:
#                 chunks.append({
#                     "text": current_chunk.strip(),
#                     "start_time": chunk_start,
#                     "end_time": seg["start"],
#                 })
#                 words = current_chunk.split()
#                 current_chunk = " ".join(words[-overlap:])
#                 current_tokens = len(current_chunk.split()) * 1.3
#                 chunk_start = seg["start"]
#             else:
#                 if not current_chunk:
#                     chunk_start = seg["start"]
#                 current_chunk += " " + text
#                 current_tokens += seg_tokens

#         if current_chunk:
#             chunks.append({
#                 "text": current_chunk.strip(),
#                 "start_time": chunk_start,
#                 "end_time": segments[-1]["start"] + segments[-1]["duration"],
#             })
#         return chunks

#     async def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
#         client = get_embedding_client("cohere")
#         batch_size = 96  # الحد الأقصى للنصوص لكل طلب
#         all_embeddings: List[List[float]] = []

#         # تقسيم النصوص في دفعات صغيرة
#         for i in range(0, len(texts), batch_size):
#             batch = texts[i:i + batch_size]
#             input_data = EmbeddingInput(texts=batch)
#             response = await client.embed(
#                 input=input_data,
#                 model="embed-multilingual-v3.0",
#                 input_type="search_document",
#             )
#             all_embeddings.extend(response.embeddings)

#         return all_embeddings

#     def _average_embedding(self, embeddings: List[List[float]]) -> Optional[List[float]]:
#         if not embeddings:
#             return None
#         n = len(embeddings)
#         dim = len(embeddings[0])
#         return [sum(e[i] for e in embeddings) / n for i in range(dim)]



import re
from typing import List, Dict, Optional
from uuid import UUID
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from pgvector.sqlalchemy import Vector
from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled
from pytubefix import YouTube

from src.LLM_Clients.embedding_factory import get_embedding_client
from src.LLM_Clients.embedding_base import EmbeddingInput
from src.LLM_Clients.factory import get_llm_client
from src.models.video_embedding import VideoEmbedding
from src.models.video_chunk import VideoChunk
from src.schemas.video_embedding import VideoEmbeddingRead, ChunkEmbeddingRead


class VideoEmbeddingService:
    def __init__(self, db: AsyncSession):
            self.db = db

    async def process_and_embed_video(
            self,
            url: str,
            user_id: UUID,
            language: str = "en",
            chunk_size_tokens: int = 512,
            ) -> VideoEmbeddingRead:
            video_id = self._extract_video_id(url)
            if not video_id:
                raise ValueError("Invalid YouTube URL")

            metadata = self._get_video_metadata(video_id)
            transcript_segments = self._get_transcript(video_id, language)
            if not transcript_segments:
                raise ValueError("No captions/transcript available for this video")

            chunks = self._chunk_transcript(transcript_segments, max_tokens=chunk_size_tokens)
            texts = [c["text"] for c in chunks]

            embeddings = await self._generate_embeddings(texts)
            for i, chunk in enumerate(chunks):
                chunk["embedding"] = embeddings[i]

            avg_emb = self._average_embedding(embeddings) if embeddings else None

            # تحقق من وجود الفيديو مسبقًا لتجنب duplicate key
            stmt = select(VideoEmbedding).where(VideoEmbedding.user_id == user_id, VideoEmbedding.url == url)
            existing = (await self.db.execute(stmt)).scalars().first()
            if existing:
                video_embedding = existing
            else:
                video_embedding = VideoEmbedding(
                    user_id=user_id,
                    url=url,
                    title=metadata["title"],
                    author=metadata["author"],
                    avg_embedding=avg_emb,
                )
                self.db.add(video_embedding)
                try:
                    await self.db.flush()  # get ID
                except IntegrityError:
                    await self.db.rollback()
                    video_embedding = (await self.db.execute(stmt)).scalars().first()

                # إضافة chunks فقط لو الفيديو جديد
                if not existing:
                    for chunk in chunks:
                        video_chunk = VideoChunk(
                            video_embedding_id=video_embedding.id,
                            text=chunk["text"],
                            start_time=chunk["start_time"],
                            end_time=chunk["end_time"],
                            embedding=chunk["embedding"],
                        )
                        self.db.add(video_chunk)

                await self.db.commit()

            # استرجاع الفيديو مع chunks لتجنب MissingGreenlet
            stmt_full = (
                select(VideoEmbedding)
                .where(VideoEmbedding.id == video_embedding.id)
                .options(selectinload(VideoEmbedding.chunks))
            )
            result = await self.db.execute(stmt_full)
            video_embedding_full = result.scalars().first()
            if not video_embedding_full:
                raise ValueError("Failed to fetch saved video embedding")

            # بناء الـ Pydantic schema يدويًا
            read_model = VideoEmbeddingRead(
                id=str(video_embedding_full.id),
                user_id=str(video_embedding_full.user_id),
                url=video_embedding_full.url,
                title=video_embedding_full.title,
                author=video_embedding_full.author,
                avg_embedding=video_embedding_full.avg_embedding,
                created_at=video_embedding_full.created_at,
                updated_at=video_embedding_full.updated_at,
                chunks=[
                    ChunkEmbeddingRead(
                        text=c.text,
                        start_time=c.start_time,
                        end_time=c.end_time,
                        embedding=c.embedding
                    ) for c in video_embedding_full.chunks
                ]
            )

            return read_model

    async def answer_question(
        self,
        video_id: UUID,
        user_id: UUID,
        question: str,
        max_chunks: int = 5,
    ) -> Dict[str, str]:
        # ── Your existing retrieval logic (unchanged) ──
        stmt = select(VideoEmbedding).where(
            VideoEmbedding.id == video_id,
            VideoEmbedding.user_id == user_id,
        )
        video = (await self.db.execute(stmt)).scalars().first()
        if not video:
            raise ValueError("Video not found or not owned by user")
    
        question_embedding = (await self._generate_embeddings([question]))[0]
    
        stmt_chunks = (
            select(VideoChunk)
            .where(VideoChunk.video_embedding_id == video_id)
            .order_by(VideoChunk.embedding.cosine_distance(question_embedding))
            .limit(max_chunks)
        )
        relevant_chunks = (await self.db.execute(stmt_chunks)).scalars().all()
    
        if not relevant_chunks:
            return {"answer": "No relevant context found in video transcript."}
    
        context = "\n\n".join(
            f"[{chunk.start_time:.1f}s – {chunk.end_time:.1f}s] {chunk.text.strip()}"
            for chunk in relevant_chunks
        )
    
        # ── Prompt ──
        full_prompt = f"""
    Video: {video.title}
    Author: {video.author}
    
    Context:
    {context}
    
    Question: {question}
    
    Rules:
    - Answer using ONLY the provided context.
    - If the information is not in the transcript, reply exactly: "The transcript does not contain this information."
    - Be concise. Quote timestamps when relevant.
    """
    
        client = get_llm_client("cohere")
    
        try:
            response = await client.chat_completion(
                model="command-a-03-2025",  # or command-r-plus-08-2024, command-r-08-2024, etc.
                messages=[
                    {"role": "system", "content": "You are a precise assistant that follows instructions strictly."},
                    {"role": "user",   "content": full_prompt}
                ],
                temperature=0.3,
                max_tokens=800,
            )
    
            # ───────────────────────────────────────────────
            #   RESPONSE EXTRACTION – try patterns in order
            # ───────────────────────────────────────────────
            answer_text = None
    
            # Pattern 1: Cohere v2 style (most common in recent wrappers)
            if hasattr(response, 'message') and response.message:
                if hasattr(response.message, 'content') and response.message.content:
                    if isinstance(response.message.content, list) and response.message.content:
                        answer_text = response.message.content[0].text
    
            # Pattern 2: .text attribute (some wrappers simplify it)
            if answer_text is None and hasattr(response, 'text'):
                answer_text = response.text
    
            # Pattern 3: .content attribute
            if answer_text is None and hasattr(response, 'content'):
                if isinstance(response.content, str):
                    answer_text = response.content
                elif isinstance(response.content, list) and response.content:
                    answer_text = response.content[0].text if hasattr(response.content[0], 'text') else str(response.content[0])
    
            # Pattern 4: dict-like response
            if answer_text is None and isinstance(response, dict):
                if 'text' in response:
                    answer_text = response['text']
                elif 'message' in response and isinstance(response['message'], dict):
                    if 'content' in response['message']:
                        content = response['message']['content']
                        if isinstance(content, str):
                            answer_text = content
                        elif isinstance(content, list) and content:
                            answer_text = content[0].get('text', str(content[0]))
    
            # Pattern 5: fallback – last resort
            if answer_text is None:
                answer_text = str(response).strip()
                # Optional: log this case so you know it happened
                print("WARNING: Used str(response) fallback for Cohere response")
    
            # Clean up and return
            answer_text = (answer_text or "").strip()
            if not answer_text:
                answer_text = "(empty response from model)"
    
            return {"answer": answer_text}
    
        except Exception as e:
            import traceback
            print("Cohere call failed:", traceback.format_exc())
            return {"answer": f"Cohere generation failed: {str(e)}"}

        # ── Helpers ──
    def _extract_video_id(self, url: str) -> Optional[str]:
        match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
        return match.group(1) if match else None

    def _get_video_metadata(self, video_id: str) -> Dict[str, str]:
        yt = YouTube(f"https://www.youtube.com/watch?v={video_id}")
        return {"title": yt.title, "author": yt.author}

    def _get_transcript(self, video_id: str, lang: str) -> Optional[List[Dict]]:
        try:
            yt_api = YouTubeTranscriptApi()
            transcript_data = yt_api.fetch(video_id, languages=[lang]).to_raw_data()
            segments = [
                {"text": seg["text"], "start": seg["start"], "duration": seg["duration"]}
                for seg in transcript_data
            ]
            return segments
        except (TranscriptsDisabled, NoTranscriptFound):
            return None

    def _chunk_transcript(self, segments: List[Dict], max_tokens: int = 512, overlap: int = 100) -> List[Dict]:
        chunks = []
        current_chunk = ""
        current_tokens = 0
        chunk_start = None

        for seg in segments:
            text = seg["text"].strip()
            if not text:
                continue
            seg_tokens = len(text.split()) * 1.3
            if current_tokens + seg_tokens > max_tokens and current_chunk:
                chunks.append({
                    "text": current_chunk.strip(),
                    "start_time": chunk_start,
                    "end_time": seg["start"],
                })
                words = current_chunk.split()
                current_chunk = " ".join(words[-overlap:])
                current_tokens = len(current_chunk.split()) * 1.3
                chunk_start = seg["start"]
            else:
                if not current_chunk:
                    chunk_start = seg["start"]
                current_chunk += " " + text
                current_tokens += seg_tokens

        if current_chunk:
            chunks.append({
                "text": current_chunk.strip(),
                "start_time": chunk_start,
                "end_time": segments[-1]["start"] + segments[-1]["duration"],
            })
        return chunks

    async def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        client = get_embedding_client("cohere")
        batch_size = 96  # الحد الأقصى للنصوص لكل طلب
        all_embeddings: List[List[float]] = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            input_data = EmbeddingInput(texts=batch)
            response = await client.embed(
                input=input_data,
                model="embed-multilingual-v3.0",
                input_type="search_document",
            )
            all_embeddings.extend(response.embeddings)

        return all_embeddings

    def _average_embedding(self, embeddings: List[List[float]]) -> Optional[List[float]]:
        if not embeddings:
            return None
        n = len(embeddings)
        dim = len(embeddings[0])
        return [sum(e[i] for e in embeddings) / n for i in range(dim)]