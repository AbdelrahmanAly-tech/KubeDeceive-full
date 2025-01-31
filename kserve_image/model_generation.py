import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
import os
import joblib
import pickle

# Load the encoded data
encoded_normal = np.load('encoded_normal.npy')
encoded_attack = np.load('encoded_attack.npy')

# Assume last column in encoded_attack is labels
normal_labels = np.zeros(encoded_normal.shape[0])
attack_labels = encoded_attack[:, -1]

# Remove labels from encoded attack data
encoded_attack = encoded_attack[:, :-1]
encoded_normal = encoded_normal[:, :-1]

# Combine encoded data and labels
X = np.concatenate((encoded_normal, encoded_attack))
y = np.concatenate((normal_labels, attack_labels))

# One-hot encode the labels if necessary (depends on Naive Bayes variant)
# y = to_categorical(y)

# Apply PCA for dimensionality reduction
pca = PCA(n_components=2)  # Choose the number of components
X_pca = pca.fit_transform(X)

# Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X_pca, y, test_size=0.3, random_state=42)

# Initialize and train Naive Bayes classifier
nb_classifier = GaussianNB()
nb_classifier.fit(X_train, y_train)

# Predict and evaluate the classifier
y_pred = nb_classifier.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f'Accuracy: {accuracy:.2f}')
print(classification_report(y_test, y_pred))

joblib.dump(nb_classifier, 'modelv2.pkl')
joblib.dump(pca, 'pcav2.pkl')



# Save the models

with open('modelv2.pkl', 'wb') as f:
    pickle.dump(nb_classifier, f)
with open('pcav2.pkl', 'wb') as f:
    pickle.dump(pca, f)
