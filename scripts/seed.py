import asyncio
import random
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.models import Project, MergeRequest, AnalysisResult
from app.core.database import Base, DATABASE_URL

async def seed():
    engine = create_async_engine(DATABASE_URL)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # Projetos
        projects = [
            Project(name="Frontend App"),
            Project(name="Backend Core"),
            Project(name="Infrastructure Dashboard"),
        ]
        session.add_all(projects)
        await session.commit()

        authors = ["Luigi", "Antigravity", "Dev_User", "Main_Contributor"]
        
        # Merge Requests e Analyses
        for project in projects:
            for i in range(15): # 15 MRs per project
                author = random.choice(authors)
                status_mr = random.choice(["done", "pending", "processing", "error"])
                
                mr = MergeRequest(
                    project_id=project.id,
                    author_name=author,
                    status=status_mr
                )
                session.add(mr)
                await session.flush()

                if status_mr == "done":
                    score = random.randint(30, 100)
                    # Regra de negócio:
                    # < 50 -> error
                    # 50-79 -> warning
                    # >= 80 -> success
                    if score < 50:
                        status_analysis = "error"
                    elif score < 80:
                        status_analysis = "warning"
                    else:
                        status_analysis = "success"

                    analysis = AnalysisResult(
                        merge_request_id=mr.id,
                        score=score,
                        status=status_analysis
                    )
                    session.add(analysis)

        await session.commit()
        print("Seed finalizado com sucesso!")

if __name__ == "__main__":
    asyncio.run(seed())
