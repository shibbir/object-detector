import keras
import numpy as np
from pprint import pprint
from keras.preprocessing import image
from keras.applications import imagenet_utils

model = keras.applications.MobileNetV2(
    weights="imagenet",
    classifier_activation="softmax"
)

image_path = "image1.jpg";
img = image.load_img(image_path, target_size=(224, 224))
img_array = image.img_to_array(img)
img_array = np.expand_dims(img_array, axis=0)
img_array = img_array/255.0
predictions = model.predict(img_array)
results = imagenet_utils.decode_predictions(predictions)

pprint(results)
