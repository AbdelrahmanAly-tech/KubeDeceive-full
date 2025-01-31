import numpy as np
import pandas as pd
from kserve import Model, InferRequest, InferResponse, InferOutput, ModelServer
from sklearn.decomposition import PCA
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, MaxAbsScaler, PowerTransformer
from tensorflow.keras.models import load_model
import kserve
import pickle
from kserve.utils.utils import generate_uuid
import logging
import concurrent.futures
import http.server
import json

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

class CustomModel(Model):
    def __init__(self, name: str):
        super().__init__(name)
        self.name = name
        self.ready = False

    def load(self) -> bool:
        with open("encoderv2.pkl", "rb") as f:
            self.encoder = pickle.load(f)
        with open("modelv2.pkl", "rb") as f:
            self.nb_classifier = pickle.load(f)
        with open("pcav2.pkl", "rb") as f:
            self.pca = pickle.load(f)
        with open("scalerv2.pkl", "rb") as f:
            self.scaler = pickle.load(f)
        self.ready = True
        return self.ready

    def predict(self, payload: dict, headers: dict) -> InferResponse:

        logging.info("Predict function called")
        if payload is None:
            raise ValueError("Payload cannot be None")
        #pass
        #payload = self.koko()
        data_dict = payload['inputs'][0]['data']
        data = pd.DataFrame.from_dict(data_dict)

        selected_columns = ["Flow Duration", "Total Fwd Packet", "Total Bwd packets", "Total Length of Fwd Packet",
                            "Total Length of Bwd Packet", "Fwd Packet Length Max", "Fwd Packet Length Min",
                            "Fwd Packet Length Mean", "Fwd Packet Length Std", "Bwd Packet Length Max",
                            "Bwd Packet Length Min", "Bwd Packet Length Mean", "Bwd Packet Length Std", "Flow Bytes/s",
                            "Flow Packets/s", "Flow IAT Mean", "Flow IAT Std", "Flow IAT Max", "Flow IAT Min",
                            "Fwd IAT Total", "Fwd IAT Mean", "Fwd IAT Std", "Fwd IAT Max", "Fwd IAT Min", "Bwd IAT Total",
                            "Bwd IAT Mean", "Bwd IAT Std", "Bwd IAT Max", "Bwd IAT Min", "Fwd PSH Flags", "Bwd PSH Flags",
                            "Fwd RST Flags", "Bwd RST Flags", "Fwd Header Length", "Bwd Header Length", "Fwd Packets/s",
                            "Bwd Packets/s", "Packet Length Min", "Packet Length Max", "Packet Length Mean",
                            "Packet Length Std", "Packet Length Variance", "FIN Flag Count", "SYN Flag Count", "RST Flag Count",
                            "PSH Flag Count", "ACK Flag Count", "Down/Up Ratio", "Average Packet Size", "Fwd Segment Size Avg",
                            "Bwd Segment Size Avg", "Fwd Bytes/Bulk Avg", "Fwd Packet/Bulk Avg", "Fwd Bulk Rate Avg",
                            "Bwd Bytes/Bulk Avg", "Bwd Packet/Bulk Avg", "Bwd Bulk Rate Avg", "Subflow Fwd Packets",
                            "Subflow Fwd Bytes", "Subflow Bwd Bytes", "FWD Init Win Bytes", "Bwd Init Win Bytes",
                            "Fwd Act Data Pkts", "Fwd Seg Size Min", "Active Mean", "Active Std", "Active Max", "Active Min",
                            "Idle Mean", "Idle Std", "Idle Max", "Idle Min", "Total TCP Flow Time"]
        data = data[selected_columns]
        data = data.apply(pd.to_numeric, errors='coerce')
        data = data.dropna()  # Drop rows with non-numeric data

        input_data = data.values.astype(np.float32)
        scaled_features, encoded_features = self.preprocess_data(input_data)
        X_pca = self.pca.transform(encoded_features)
        predictions = self.nb_classifier.predict(X_pca)
        id=generate_uuid()
        # Create the response
        response = InferResponse(
                    model_name=self.name,
                    response_id=id,
                    infer_outputs=[
                        InferOutput(
                            name="predictions",
                            shape=list(predictions.shape),
                            datatype="FP32",
                            data=predictions.tolist()
                        )
                    ]
                )
        return response
    def preprocess_data(self, features):
        scaled_features = self.scaler.transform(features)
        encoded_features = self.encoder.predict(scaled_features)
        return scaled_features, encoded_features


class CustomModelServer(ModelServer):
    def __init__(self, models):
        super().__init__()
        self.models = {model.name: model for model in models}

    def start(self, models):
        for model in models:
            model.load()
        self.run_server()

    def run_server(self):
        server_address = ('', 8080)
        httpd = http.server.HTTPServer(server_address, self.RequestHandler)
        logging.info("Starting server on port 8080")
        httpd.serve_forever()

    class RequestHandler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            payload = json.loads(post_data)
            infer_response = model.predict(payload, headers=self.headers)
            print()
            response = {
                "model_name": infer_response.model_name,
                "response_id": infer_response.id,
                "infer_outputs": [
                    {
                        "name": output.name,
                        "shape": output.shape,
                        "datatype": output.datatype,
                        "data": output.data
                    } for output in infer_response.outputs
                ]
            }
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))


if __name__ == "__main__":
    model = CustomModel(name="custom-model")
    server = CustomModelServer([model])
    server.start([model])
