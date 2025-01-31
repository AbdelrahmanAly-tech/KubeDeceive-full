# KubeDeceive-full

## Overview
This repository contains a **real-time security framework** for Kubernetes environments, integrating **multi-class threat detection** and **adaptive deception** techniques.  
The system utilizes:
- **KServe** for scalable **machine learning-based threat classification**
- **CICFlowMeter** for **NetFlow feature extraction**
- **KubeDeceive** for **dynamic deployment of decoys**
- **MAPE-K loop** for continuous security adaptation  

**🔹 Detection Accuracy:** Up to 91%  
**🔹 Decoy Success Rate:** Up to 93%  
**🔹 Kubernetes Native Security Implementation**  

---

## Features
✔ **Real-time multi-class threat detection** using ML models  
✔ **Automated traffic analysis** with CICFlowMeter  
✔ **Dynamic deception strategies** via KubeDeceive  
✔ **Fully containerized** with Kubernetes & KServe integration  
✔ **Evaluation metrics** for model accuracy and deception success  

---

## Prerequisites

Before setting up the framework, ensure the following tools and software are installed:

### 🛠 Kubernetes Cluster Setup
- **KIND (Kubernetes IN Docker) v0.17.0**
- **Kubectl v1.26.3+**  
- **KServe Installation**  
  - Follow the [KServe installation guide](https://kserve.github.io/).

### Traffic Capture and Analysis
- **CICFlowMeter**  
  - Download and configure [CICFlowMeter](https://github.com/ahlashkari/CICFlowMeter).  
  - Ensure it is accessible for converting `.pcap` traffic to structured NetFlow features.

### Dependencies
- **Python 3.10**  
- **Go v1.19.2+**  
- **Docker v20.10.21+**  



## Env Re-Setup Steps  

Follow these steps to **reset and configure the environment**.

### 1️⃣ SSL Configuration  
Before setting up the cluster, ensure that **SSL certificates** are properly configured.  
Refer to the [SSL Configuration Guide](TLS_Configurations.md) for detailed instructions.

```bash

# 2️⃣ Create a new KIND cluster with audit configuration
sudo kind create cluster --config cluster_auditconf.yaml

# 3️⃣ Install KServe
sudo curl -s "https://raw.githubusercontent.com/kserve/kserve/release-0.12/hack/quick_install.sh" | sudo bash

# 4️⃣ Deploy Custom Model
sudo kubectl apply -f custom_model_isvc.yaml

# 5️⃣ Apply TLS Certificate for Webhook
sudo kubectl -n default apply -f ./tls/example-webhook-tls.yaml

# 6️⃣ Apply RBAC permissions
sudo kubectl -n default apply -f rbac.yaml

# 7️⃣ Deploy Webhook
sudo kubectl -n default apply -f webhook.yaml

# 8️⃣ Execute Overlay Script
sudo python3 ../overlay.py

# 9️⃣ Verify Deployment
kubectl get all -A

