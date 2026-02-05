## Setup & Running the Application

### 1. Upload Knowledge Base Documents
Upload all reference documents located in the `knowledgebase/` folder into Oracle Object Storage.

Ensure:
- The Object Storage bucket already exists
- Access permissions are correctly configured
- The bucket is accessible from Autonomous Database (ADB)

---

### 2. Execute Database Queries
Open `query.sql` and execute all SQL statements **step by step** in Oracle Autonomous Database 26ai.

This will:
- Create required database objects
- Configure Select AI Agent
- Register agent teams and tools

---

### 3. Clone the Repository
```bash
git clone https://github.com/revaldianggara81/insurance-agent.git'
```

---

### 4. Clone the Repository
```bash
conda create --name aiagent-py311 python=3.11
```
---

### 5. Activate Environment
```bash
conda activate aiagent-py311
```

### 6. Install Python Dependencies
``` bash
pip install -r requirements.txt
```
---

### 7. Navigate to Project Directory
``` bash
cd insurance-agent
```

---

### 8. Run the Application
``` bash
gradio main.py
```

