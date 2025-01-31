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
  ```bash
  kind version
    ```  
  - Example output:  
    ```
    kind v0.17.0 go1.19.2 linux/amd64
    ```

- **Kubectl v1.26.3+**  
  - Install and verify:  
    ```bash
    kubectl version --client
    ```  
  - Example output:  
    ```
    Client Version: v1.26.3 GoVersion: go1.19.7
    ```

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

