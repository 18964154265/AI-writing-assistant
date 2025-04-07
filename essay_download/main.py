from fastapi import FastAPI
import upload_paper

app = FastAPI()

# 注册论文路由
app.include_router(upload_paper.router)


