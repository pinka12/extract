from app.Config import ENV_PROJECT
import requests
import base64
from PIL import Image, ImageDraw
class CarDentDetector:
    def __init__(self,confidence_threshold="0.01"):
        self.api_url = "https://outline.roboflow.com/car-damage-type-detection-end-game/1"
        self.api_key = ENV_PROJECT.ROBOFLOW_KEY
        self.confidence_threshold = confidence_threshold
    def encode_image(self, image_path):
        """Encodes the image at the given path to a base64 string"""
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        return encoded_string
    def detect_dents(self, encoded_image):
        """Makes a POST request to the API and returns the response"""
        params = {
            "api_key": self.api_key,
            "confidence": self.confidence_threshold
        }
        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }
        response = requests.post(self.api_url, params=params, headers=headers, data=encoded_image)
        response.raise_for_status()  # This will raise an error for bad responses
        return response.json()
    def annotate_image(self, image_path, detections, output_path):
        """Annotate the image with the detections and save the result"""
        image = Image.open(image_path)
        # Convert to RGB if necessary
        if image.mode == 'RGBA':
            image = image.convert('RGB')
        draw = ImageDraw.Draw(image)
        # Draw annotations
        for prediction in detections['predictions']:
            points = prediction['points']
            # Create a polygon from the points
            polygon = [(point['x'], point['y']) for point in points]
            # Draw the polygon
            draw.polygon(polygon, outline='red', width=5)
        # Save the annotated image
        image.save(output_path)
    def process_image(self, image_path, output_path):
        """Encodes the image, makes a detection request, and annotates the image"""
        encoded_image = self.encode_image(image_path)
        detections = self.detect_dents(encoded_image)
        self.annotate_image(image_path, detections, output_path)
        

detector =  CarDentDetector()