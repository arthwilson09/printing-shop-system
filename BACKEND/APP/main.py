from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import engine, Base
from .routers import products, orders, inventory, dashboard, designs, users, upload, customers

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Printing Shop API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/uploads", StaticFiles(directory="app/uploads"), name="uploads")

# Include routers
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(inventory.router)
app.include_router(dashboard.router)
app.include_router(designs.router)
app.include_router(users.router)
app.include_router(upload.router)
app.include_router(customers.router)  # Add this line

@app.get("/")
def root():
    return {"message": "Printing Shop API is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}