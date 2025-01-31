import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, MaxAbsScaler,PowerTransformer
from tensorflow.keras.layers import Input, Dense
from tensorflow.keras.models import Model
import os
import joblib
import argparse
import pickle
# Create the parser
parser = argparse.ArgumentParser(description='Autoencoder Parameter Tuning')

# Add arguments
parser.add_argument('--epochs', type=int, default=50, help='Number of epochs')
parser.add_argument('--optimizer', type=str, default='adam', help='Optimizer to use')
parser.add_argument('--activation_encode', type=str, default='relu', help='Activation function for encode')
parser.add_argument('--activation_decode', type=str, default='relu', help='Activation function for decode')
parser.add_argument('--input_dim', type=int, default=10, help='Dimension of the encoding layer')


# Parse the arguments
args = parser.parse_args()


# Function to load data from CSV files into a DataFrame
def load_data(files):
    # Read CSV files, drop any missing values, and concatenate into a single DataFrame
    data_list = [pd.read_csv(file).dropna() for file in files]
    return pd.concat(data_list, ignore_index=True)

# Function to select specified features
def select_specified_features(data, selected_columns):
    return data[selected_columns]

# Function to preprocess and standardize the data
def preprocess_data(features):
    #return features
    # Initialize a StandardScaler
    #scaler = StandardScaler()
    #scaler = RobustScaler()
    global scaler
    scaler = MinMaxScaler()
    # Fit and transform the features using the scaler
    scaled_features = scaler.fit_transform(features)
    return scaled_features

# Function to build the autoencoder model
def build_autoencoder(input_dim, encoding_dim):
    # Input layer with the original feature dimension
    input_layer = Input(shape=(input_dim,))
    # Encoded representation of the input with the desired encoding dimension
    encoded = Dense(encoding_dim, activation= args.activation_encode)(input_layer)
    # Reconstruction of the input from the encoded representation
    decoded = Dense(input_dim, activation= args.activation_decode)(encoded)
    # Complete autoencoder model
    autoencoder = Model(input_layer, decoded)
    # Compile the autoencoder with adam optimizer and mean squared error loss
    autoencoder.compile(optimizer=args.optimizer, loss='mean_squared_error')
    # Encoder model to extract the encoded representation separately
    encoder = Model(input_layer, encoded)
    return autoencoder, encoder

# Define the selected columns
selected_columns = ["Flow Duration","Total Fwd Packet","Total Bwd packets","Total Length of Fwd Packet","Total Length of Bwd Packet","Fwd Packet Length Max","Fwd Packet Length Min","Fwd Packet Length Mean","Fwd Packet Length Std","Bwd Packet Length Max","Bwd Packet Length Min","Bwd Packet Length Mean","Bwd Packet Length Std","Flow Bytes/s","Flow Packets/s","Flow IAT Mean","Flow IAT Std","Flow IAT Max","Flow IAT Min","Fwd IAT Total","Fwd IAT Mean","Fwd IAT Std","Fwd IAT Max","Fwd IAT Min","Bwd IAT Total","Bwd IAT Mean","Bwd IAT Std","Bwd IAT Max","Bwd IAT Min","Fwd PSH Flags","Bwd PSH Flags","Fwd RST Flags","Bwd RST Flags","Fwd Header Length","Bwd Header Length","Fwd Packets/s","Bwd Packets/s","Packet Length Min","Packet Length Max","Packet Length Mean","Packet Length Std","Packet Length Variance","FIN Flag Count","SYN Flag Count","RST Flag Count","PSH Flag Count","ACK Flag Count","Down/Up Ratio","Average Packet Size","Fwd Segment Size Avg","Bwd Segment Size Avg","Fwd Bytes/Bulk Avg","Fwd Packet/Bulk Avg","Fwd Bulk Rate Avg","Bwd Bytes/Bulk Avg","Bwd Packet/Bulk Avg","Bwd Bulk Rate Avg","Subflow Fwd Packets","Subflow Fwd Bytes","Subflow Bwd Bytes","FWD Init Win Bytes","Bwd Init Win Bytes","Fwd Act Data Pkts","Fwd Seg Size Min","Active Mean","Active Std","Active Max","Active Min","Idle Mean","Idle Std","Idle Max","Idle Min","Total TCP Flow Time","Label"]

# Input: Paths to your CSV files
file_names  = os.listdir("./benign")
normal_files = [os.path.join("./benign", file_name) for file_name in file_names]
file_names  = os.listdir("./malicious")
attack_files =[os.path.join("./malicious", file_name) for file_name in file_names]

# Load your datasets
normal_data = select_specified_features(load_data(normal_files), selected_columns)
attack_data = select_specified_features(load_data(attack_files), selected_columns)

# Separate features and labels
normal_features = normal_data.drop('Label', axis=1)
normal_labels = normal_data['Label']
attack_features = attack_data.drop('Label', axis=1)
attack_labels = attack_data['Label']

# Combine feature data for the autoencoder (without labels)
combined_features = pd.concat([normal_features, attack_features], ignore_index=True)

# Preprocess and standardize the feature data
scaled_combined_features = preprocess_data(combined_features)

# Define the dimensionality of the input and the encoded representation
input_dim = 73  # Number of selected features
encoding_dim = args.input_dim  # Size of the encoded representation

# Build and compile the autoencoder
autoencoder, encoder = build_autoencoder(input_dim, encoding_dim)

# Train the autoencoder using the combined and standardized feature data
autoencoder.fit(scaled_combined_features, scaled_combined_features,
                epochs= args.epochs,
                batch_size=256,
                shuffle=True,
                validation_split=0.2)

#validation_loss = autoencoder.evaluate(scaled_combined_features, scaled_combined_features)
#print(f'Validation Loss: {validation_loss}')
#exit()

# Use the encoder to transform the data into a lower-dimensional encoded representation
encoded_features = encoder.predict(scaled_combined_features)

# Split the encoded data back into normal and attack datasets based on the original indices
num_normal_records = normal_features.shape[0]
encoded_normal_features = encoded_features[:num_normal_records]
encoded_attack_features = encoded_features[num_normal_records:]

# Reattach the labels to the encoded features
encoded_normal = np.hstack((encoded_normal_features, normal_labels.values.reshape(-1, 1)))
encoded_attack = np.hstack((encoded_attack_features, attack_labels.values.reshape(-1, 1)))

# Output: Save the encoded data with labels for further SVM training
np.save('encoded_normal.npy', encoded_normal)  # Encoded benign traffic with labels
np.save('encoded_attack.npy', encoded_attack)  # Encoded malicious traffic with labels

# The encoded_normal.npy and encoded_attack.npy files can now be used as input
# for training an SVM model in a separate script (such as svm.py).



with open('scalerv2.pkl', 'wb') as f:
    pickle.dump(scaler, f)
with open('autoencoderv2.pkl', 'wb') as f:
    pickle.dump(autoencoder, f)
with open('encoderv2.pkl', 'wb') as f:
    pickle.dump(encoder, f)
#Auto-Encoder start with 10 or 16 bottelneck layer (zoom) pitorsh or tensor flow --> K-means Clustering 20 (zoom)---> SVM
#co-pilot --> github