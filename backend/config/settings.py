from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Unified Asset & Operations Brain"
    GEMINI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    EMBEDDING_MODEL: str = "BAAI/bge-large-en-v1.5"
    QDRANT_COLLECTION: str = "industrial_documents"
    CHUNK_SIZE: int = 400
    CHUNK_OVERLAP: int = 80
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USERNAME: str = "neo4j"
    NEO4J_PASSWORD: str = "password"

    class Config:
        env_file = ".env"


settings = Settings()
