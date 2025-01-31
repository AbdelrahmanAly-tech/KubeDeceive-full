import re
import yaml
import time
import subprocess
import os

def extract_valid_ips(file_path):
    """ Extracts and validates IPs from a given file """
    valid_ips = []
    ip_pattern = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

    if not os.path.exists(file_path):
        print(f"Warning: IPs file '{file_path}' not found. Skipping.")
        return ""

    with open(file_path, "r") as file:
        for line in file:
            line = line.strip()
            if ip_pattern.match(line):
                valid_ips.append(line)

    return "\n".join(valid_ips)


def read_usernames(file_path):
    """ Reads usernames from a file """
    usernames = []

    if not os.path.exists(file_path):
        print(f"Warning: Usernames file '{file_path}' not found. Skipping.")
        return ""

    with open(file_path, "r") as file:
        for line in file:
            username = line.strip()
            if username:
                usernames.append(username)

    return "\n".join(usernames)


def create_conf(secret_label, usernames_file_path, ips_file_path):
    """ Creates a ConfigMap for whitelisted IPs and users """
    data = {
        "ip-list.txt": extract_valid_ips(ips_file_path),
        "usernames.txt": read_usernames(usernames_file_path),
        "keys.txt": secret_label
    }

    config_map = {
        "apiVersion": "v1",
        "kind": "ConfigMap",
        "metadata": {
            "name": "my-config"
        },
        "data": data
    }

    with open("configmap.yaml", "w") as f:
        yaml.dump(config_map, f, default_flow_style=False)

    print("✅ ConfigMap YAML written to configmap.yaml.")


def run_kubectl(command, namespace="default", check=True, silent=False):
    """ Helper function to execute kubectl commands """
    full_command = f"sudo kubectl -n {namespace} {command}" if namespace else f"sudo kubectl {command}"
    try:
        print(f"🚀 Executing: {full_command}")
        subprocess.run(full_command, shell=True, check=check, stdout=subprocess.DEVNULL if silent else None, stderr=subprocess.DEVNULL if silent else None)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error executing command: {full_command}")
        raise e


# Configure Whitelist (Optional)
add_conf = input('''- Write "1" to run without whitelisting Conf  
- Write "2" for Add Whitelisting Conf 
- Your choice: ''')

if add_conf == "2":
    secret_label = input("🔑 Enter the secret label to bypass KubeDeceive: ")
    usernames_file_path = input("👤 Enter the trusted username file path: ")
    ips_file_path = input("🌍 Enter the allowed IPs file path: ")
    create_conf(secret_label, usernames_file_path, ips_file_path)

# Step 1: Update ConfigMap
run_kubectl("delete configmap my-config", check=False, silent=True)
run_kubectl("apply -f configmap.yaml", silent=True)

# Step 2: Remove Existing Webhook Resources
run_kubectl("delete MutatingWebhookConfiguration example-webhook", check=False, silent=True)
run_kubectl("delete deployment example-webhook", check=False, silent=True)

# Step 3: Deploy Custom Model
run_kubectl("apply -f ./Yaml_files/custom_model_isvc.yaml")

# Step 4: Apply TLS Certificate for Webhook <Ensure TLS setup is completed>
run_kubectl("apply -f ./Yaml_files/example-webhook-tls.yaml")

# Step 5: Apply RBAC permissions
run_kubectl("apply -f ./Yaml_files/rbac.yaml")

# Step 6: Deploy Webhook
run_kubectl("apply -f ./Yaml_files/webhook.yaml")

# Step 7: Apply Persistent Volume and PVC
run_kubectl("apply -f ./Yaml_files/pv-pvc.yaml")

# Step 8: Build & Push Updated Docker Image
try:
    print("🛠 Building and pushing the updated Docker image...")
    docker_build_command = "sudo docker build . -t abdulrhmanaly/webhook-ksniff:v3.6"
    docker_push_command = "sudo docker push abdulrhmanaly/webhook-ksniff:v3.6"
    
    subprocess.run(docker_build_command, shell=True, check=True)
    print("✅ Build completed. Starting push process...")
    subprocess.run(docker_push_command, shell=True, check=True)

except subprocess.CalledProcessError as e:
    print("❌ Error occurred during Docker build or push:", e)
    raise e

# Step 9: Create New Deployment
run_kubectl("apply -f ./Yaml_files/deployment.yaml")

# Step 10: Wait for Deployment to Be Ready
print("⏳ Waiting for the deployment to be ready...")
while True:
    try:
        run_kubectl("wait --for=condition=available deployment/example-webhook")
        break  # Break the loop if the deployment is ready
    except subprocess.CalledProcessError:
        time.sleep(1)  # Wait for 1 second before checking again

# Step 11: Deploy CICFlowMeter
run_kubectl("apply -f ./Yaml_files/cicflowmeter-deployment.yaml")
