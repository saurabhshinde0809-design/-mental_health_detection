import numpy as np
import json
import os

class SimpleMLP:
    """
    A lightweight Multi-Layer Perceptron implementation using NumPy.
    Designed for inference in environments without PyTorch/TensorFlow.
    """
    def __init__(self, input_size, hidden_size, output_size):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        
        # Initialize weights and biases
        # He initialization for ReLU
        self.W1 = np.random.randn(input_size, hidden_size) * np.sqrt(2. / input_size)
        self.b1 = np.zeros((1, hidden_size))
        
        # Xavier initialization for Sigmoid
        self.W2 = np.random.randn(hidden_size, output_size) * np.sqrt(1. / hidden_size)
        self.b2 = np.zeros((1, output_size))

    def relu(self, x):
        return np.maximum(0, x)

    def sigmoid(self, x):
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))

    def forward(self, X):
        """
        Forward pass through the network.
        X shape: (1, input_size)
        """
        # Layer 1
        self.z1 = np.dot(X, self.W1) + self.b1
        self.a1 = self.relu(self.z1)
        
        # Layer 2 (Output)
        self.z2 = np.dot(self.a1, self.W2) + self.b2
        self.a2 = self.sigmoid(self.z2)
        
        return self.a2

    def save_weights(self, filepath):
        """Save weights and biases to a JSON file."""
        data = {
            "input_size": self.input_size,
            "hidden_size": self.hidden_size,
            "output_size": self.output_size,
            "W1": self.W1.tolist(),
            "b1": self.b1.tolist(),
            "W2": self.W2.tolist(),
            "b2": self.b2.tolist()
        }
        with open(filepath, 'w') as f:
            json.dump(data, f)

    @classmethod
    def load_weights(cls, filepath):
        """Load weights and biases from a JSON file."""
        if not os.path.exists(filepath):
            return None
            
        with open(filepath, 'r') as f:
            data = json.load(f)
            
        mlp = cls(data["input_size"], data["hidden_size"], data["output_size"])
        mlp.W1 = np.array(data["W1"])
        mlp.b1 = np.array(data["b1"])
        mlp.W2 = np.array(data["W2"])
        mlp.b2 = np.array(data["b2"])
        
        return mlp

    def train_step(self, X, y, learning_rate=0.01):
        """Simple backpropagation step for a single sample or batch."""
        # Forward
        output = self.forward(X)
        
        # Backward
        # Loss: Mean Squared Error or Binary Cross Entropy
        # dL/da2 (for MSE: 2*(a2 - y))
        da2 = output - y
        
        # Layer 2 gradients
        dz2 = da2 * (output * (1 - output)) # sigmoid derivative
        dW2 = np.dot(self.a1.T, dz2)
        db2 = np.sum(dz2, axis=0, keepdims=True)
        
        # Layer 1 gradients
        da1 = np.dot(dz2, self.W2.T)
        dz1 = da1.copy()
        dz1[self.z1 <= 0] = 0 # ReLU derivative
        dW1 = np.dot(X.T, dz1)
        db1 = np.sum(dz1, axis=0, keepdims=True)
        
        # Update
        self.W1 -= learning_rate * dW1
        self.b1 -= learning_rate * db1
        self.W2 -= learning_rate * dW2
        self.b2 -= learning_rate * db2
        
        return np.mean(np.square(da2))
