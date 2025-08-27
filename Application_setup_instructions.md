
# How to Run the Application

Follow the steps below to set up and run the application on your local machine:

---

### 1. Create a Virtual Environment
```bash
python -m venv venv
```

Activate the virtual environment:  
- **Windows**
  ```bash
  venv\Scripts\activate
  ```
- **Linux/MacOS**
  ```bash
  source venv/bin/activate
  ```

---

### 2. Install Dependencies  
Install all required packages from `requirements.txt`:
```bash
pip install -r requirements.txt
```

---

### 3. Run the Application  
Start the FastAPI application using Uvicorn:
```bash
uvicorn main:app --reload --port 8080
```

---

### 4. Access the Application  
Once the server is running, click or open the following URL in your browser:  
👉 [http://127.0.0.1:8080](http://127.0.0.1:8080)  

You can also view the **interactive API documentation** at:  
- Swagger UI: [http://127.0.0.1:8080/docs](http://127.0.0.1:8080/docs)  
- ReDoc: [http://127.0.0.1:8080/redoc](http://127.0.0.1:8080/redoc)  
