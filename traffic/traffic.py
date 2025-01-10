import cv2
import numpy as np
import os
import sys
import tensorflow as tf

from tensorflow.keras import layers, models
from sklearn.model_selection import train_test_split

import pickle

EPOCHS = 10
IMG_WIDTH = 30
IMG_HEIGHT = 30
# NUM_CATEGORIES = 43
NUM_CATEGORIES = 3

TEST_SIZE = 0.4


def main():
    os.environ['CUDA_VISIBLE_DEVICES'] = '-1'

    # Check command-line arguments
    if len(sys.argv) not in [2, 3]:
        sys.exit("Usage: python traffic.py data_directory [model.h5]")

    # Get image arrays and labels for all image files
    images, labels = load_data(sys.argv[1])

    # Split data into training and testing sets
    labels = tf.keras.utils.to_categorical(labels)
    x_train, x_test, y_train, y_test = train_test_split(
        np.array(images), np.array(labels), test_size=TEST_SIZE
    )

    # Get a compiled neural network
    model = get_model()

    # Fit model on training data
    model.fit(x_train, y_train, epochs=EPOCHS)

    # Evaluate neural network performance
    model.evaluate(x_test,  y_test, verbose=2)

    # Save model to file
    if len(sys.argv) == 3:
        filename = sys.argv[2]
        model.save(filename)
        print(f"Model saved to {filename}.")

def list_folder(path):
    # ignore hidden files
    for f in os.listdir(path):
        if not f.startswith('.'):
            yield os.path.join(path, f)

def add_edited_to_filename(file_path):
    """
    Given a file path, return a new file path with 'edited' added to the file name.
    """
    dir_name = os.path.dirname(file_path)
    base_name = os.path.basename(file_path)
    name, ext = os.path.splitext(base_name)
    new_name = f"{name}_edited{ext}"
    return os.path.join(dir_name, new_name)

def load_data(data_dir):
    """
    Load image data from directory `data_dir`.

    Assume `data_dir` has one directory named after each category, numbered
    0 through NUM_CATEGORIES - 1. Inside each category directory will be some
    number of image files.

    Return tuple `(images, labels)`. `images` should be a list of all
    of the images in the data directory, where each image is formatted as a
    numpy ndarray with dimensions IMG_WIDTH x IMG_HEIGHT x 3. `labels` should
    be a list of integer labels, representing the categories for each of the
    corresponding `images`.
    """
    cache_path = os.path.join(os.getcwd(), 'cache.pickle')

    labels = []
    if os.path.exists(cache_path) == False:
        
        list_of_images = []
    
        full_data_dir = os.path.join(os.getcwd(), data_dir)
        
        for subdir in list_folder(full_data_dir):
            label = int(os.path.split(subdir)[-1])
            for image_name in os.listdir(subdir):
                full_img_path = os.path.join(subdir, image_name)
                
                image = cv2.imread(full_img_path)
                image = cv2.resize(image, (IMG_WIDTH, IMG_HEIGHT))
                
                new_image_path = add_edited_to_filename(full_img_path)
                cv2.imwrite(new_image_path, image)
                list_of_images.append(image)
                labels.append(label)
        
        with open(cache_path, 'wb+') as handle:
            pickle.dump((list_of_images, labels), handle, protocol=pickle.HIGHEST_PROTOCOL)
            
    else:
        with open(cache_path, 'rb') as handle:
            (list_of_images, labels) = pickle.load(handle)
    
    print("Completed load images")
    return list_of_images, labels

def get_model():
    """
    Returns a compiled convolutional neural network model. Assume that the
    `input_shape` of the first layer is `(IMG_WIDTH, IMG_HEIGHT, 3)`.
    The output layer should have `NUM_CATEGORIES` units, one for each category.
    """
    
    model = models.Sequential()

    # 1st layer
    model.add(layers.Conv2D(32, (3, 3), activation='relu', input_shape=(IMG_WIDTH, IMG_HEIGHT, 3)))
    model.add(layers.MaxPooling2D((2, 2)))

    # 2nd layer
    model.add(layers.Conv2D(64, (3, 3), activation='relu'))
    model.add(layers.MaxPooling2D((2, 2)))

    # Flatten the output and add dense layers
    model.add(layers.Flatten())
    model.add(layers.Dense(128, activation='relu'))
    model.add(layers.Dropout(0.5))  # Add dropout for regularization
    model.add(layers.Dense(NUM_CATEGORIES, activation='softmax'))

    # Compile the model
    model.compile(optimizer='adam',
                  loss='categorical_crossentropy',
                  metrics=['accuracy'])
                  
    print(model.summary())
    return model


if __name__ == "__main__":
    main()
