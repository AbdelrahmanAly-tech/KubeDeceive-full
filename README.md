# KubeDeceive

## Overview
This repository contains a **real-time security framework** for Kubernetes environments, integrating **multi-class threat detection** and **adaptive deception** techniques.  
### 🏗️ **Core Components**  
- **KServe** for scalable **machine learning-based threat classification**
- **CICFlowMeter** for **NetFlow feature extraction**
- **KubeDeceive** for **dynamic deployment of decoys**
- **MAPE-K loop** for continuous security adaptation  
### 📈 ** Performance Metrics**  
- **Detection Accuracy:** Up to 91%  
- **Decoy Success Rate:** Up to 93%  
- **Kubernetes Native Security Implementation**  
---


## 🛡️ Features
✔ **Real-time multi-class threat detection** using ML models  
✔ **Automated traffic analysis** with CICFlowMeter  
✔ **Dynamic deception strategies** via KubeDeceive  
✔ **Fully containerized** with Kubernetes & KServe integration  
✔ **Evaluation metrics** for model accuracy and deception success  

---

## ⚙️ Prerequisites 

Before setting up the framework, ensure the following tools and software are installed:

### 🛠 Kubernetes Cluster Specs
- **KIND (Kubernetes IN Docker) v0.17.0**
- **Kubectl v1.26.3**  
- **KServe 0.12**  

### 📦 **Required Dependencies**  
- **Python 3.10**  
- **Go v1.19.2**  
- **Docker v20.10.21**  

---

## 🏗 Framework Setup Steps  

### 1️⃣ SSL Configuration  
Before setting up the cluster, ensure that **SSL certificates** are properly configured and stored in `./Yaml_files/`.  
Refer to the [SSL Configuration Guide](TLS_Configurations.md) for detailed instructions.


### 2️⃣ Create a new KIND cluster with audit configuration

`sudo kind create cluster --config cluster_auditconf.yaml`

### 3️⃣ Install KServe
`sudo curl -s "https://raw.githubusercontent.com/kserve/kserve/release-0.12/hack/quick_install.sh" | sudo bash`

### 4️⃣ Execute Overlay Script
`sudo python3 ./overlay.py`

### 5️⃣ Verify Deployment
`kubectl get all -A`

---
## 📁 Repository Structure & File References  
### **🔹 Source Code & Core Components**  
The **`Sourcecode/`** directory contains the **Go-based implementation of the deception webhook** and other core functionalities:
- **`main.go`** → implements a Kubernetes admission webhook that monitors API requests, detects privilege escalation attempts, applies deception-based defenses, captures network traffic using ksniff, and forwards extracted data to a KServe-based machine learning model for real-time threat classification.
- **`privilege_update.go`** → Handles privilege escalation and updates  
- **`dockerfile`** → Defines the Docker image for this service  
- **`go.mod` / `go.sum`** → Go dependencies  
- **`IPs.txt`** → Contains trusted IPs for access control  
- **`usernames.txt`** → List of whitelisted usernames  

### **🔹 Model Image & KServe Configuration**  
The **KServe model image** is **already built** and the used files are stored in the **`kserve_image/`** directory. This folder contains:  
- **`Dockerfile`** → Base image configuration  
- **`custom_model.py`** → Model inference logic  
- **Pretrained model files**: `modelv2.pkl`, `pcav2.pkl`, `scalerv2.pkl`, `encoderv2.pkl`, `autoencoderv2.pkl`  
- **`requirements.txt`** → Dependencies for KServe deployment  

### **🔹 Kubernetes YAML Files**  
**YAML files for configuration exist in** `Yaml_files/`:  
  - **`cicflowmeter-deployment.yaml`** → Defines **CICFlowMeter deployment**  
  - **`custom_model_isvc.yaml`** → Deploys the **KServe inference model**  
  - **`deployment.yaml`** → Deploys the **main application**  
  - **`pv-pvc.yaml`** → Persistent storage configurations  
  - **`rbac.yaml`** → RBAC configurations  
  - **`webhook.yaml`** → Webhook deployment  

### **🔹 KIND Cluster Configuration & Audit Policies**  
 **Cluster configuration:**  
  - **`cluster_auditconf.yaml`** → KIND cluster setup with audit logging  
- **Audit logging files:**  
  - **`audit-policy.yaml`** → Defines **audit policies** for Kubernetes API Server  
  - **`webhook-config.yaml`** → Webhook integration for logging  


 💡 The **Kubedeceive deployment** and **CICFlowMeter deployment** images are **already built and uploaded**, but the dockerfiles/sourcecode files exist for modifications.  



---

