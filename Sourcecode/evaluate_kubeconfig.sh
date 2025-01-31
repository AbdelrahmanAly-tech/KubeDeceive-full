#!/bin/sh

# Generate kubeconfig file with evaluated values
cat <<EOF > /var/webhookkubeconfig
apiVersion: v1
kind: Config
clusters:
- name: kind
  cluster:
    certificate-authority-data: $(cat /var/run/secrets/kubernetes.io/serviceaccount/ca.crt | base64 -w 0)
    server: https://kubernetes.default.svc
contexts:
- name: my-context
  context:
    cluster: kind
    user: my-service-account
current-context: my-context
users:
- name: my-service-account
  user:
    token: $(cat "/var/run/secrets/kubernetes.io/serviceaccount/token")
EOF