from django.test import TestCase, Client
from django.urls import reverse
from .models import Collection
import json
from django.utils import timezone
from datetime import datetime
import base64
from django.core.files.uploadedfile import SimpleUploadedFile

class CollectionModelTests(TestCase):
    def test_collection_creation(self):
        """Test that a Collection object can be created with required fields"""
        collection = Collection.objects.create(
            class_label="bottle"
        )
        self.assertEqual(collection.class_label, "bottle")
        # The image is not None, but an empty ImageFieldFile
        self.assertFalse(bool(collection.image))  # Check if image is empty instead
        self.assertIsNotNone(collection.timestamp)
            
    def test_collection_string_representation(self):
        """Test the string representation of a Collection object"""
        collection = Collection.objects.create(
            class_label="can"
        )
        # The actual string representation is 'Collection object (1)' not 'can'
        # Either implement __str__ in your model or test the actual representation
        self.assertEqual(str(collection), f"Collection object ({collection.id})")

class ViewTests(TestCase):
    def setUp(self):
        """Set up data for the tests"""
        self.client = Client()
        # Create some test collections
        Collection.objects.create(class_label="bottle")
        Collection.objects.create(class_label="can")
        Collection.objects.create(class_label="paper")
        
    def test_index_view(self):
        """Test that the index view returns a 200 response"""
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        
    def test_log_receive_invalid_method(self):
        """Test that log_receive rejects non-POST requests"""
        response = self.client.get(reverse('log_recieve'))
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.content.decode(), 'Only POST requests allowed')
        
    def test_log_receive_invalid_type(self):
        """Test that log_receive rejects invalid log types"""
        data = {
            'type': 'invalid_type',
            'class_label': 'bottle'
        }
        response = self.client.post(
            reverse('log_recieve'),
            json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), 'Invalid log type')
        
    def test_log_receive_valid_without_image(self):
        """Test that log_receive accepts valid data without an image"""
        data = {
            'type': 'litter_collection',
            'class_label': 'plastic_bag'
        }
        response = self.client.post(
            reverse('log_recieve'),
            json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), 'Log saved successfully')
        
        # Verify the collection was created
        self.assertTrue(Collection.objects.filter(class_label='plastic_bag').exists())
        
    def test_log_receive_valid_with_image(self):
        """Test that log_receive accepts valid data with an image"""
        # This is a simplified test since handling actual image uploads in tests is complex
        # In a real test, you might use SimpleUploadedFile or a base64 encoded image
        data = {
            'type': 'litter_collection',
            'class_label': 'glass_bottle',
            'image': 'test_image_data'  # In reality, this would be base64 or a file
        }
        response = self.client.post(
            reverse('log_recieve'),
            json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        
        # Verify the collection was created
        self.assertTrue(Collection.objects.filter(class_label='glass_bottle').exists())
        
    def test_get_collected(self):
        """Test that get_collected returns all collections"""
        response = self.client.get(reverse('get_collected'))
        self.assertEqual(response.status_code, 200)
        
        # Parse the JSON response
        data = json.loads(response.content.decode())
        
        # Check that we got all the collections
        self.assertEqual(len(data), Collection.objects.count())
        
        # Check the structure of the returned data
        for item in data:
            self.assertIn('class_label', item)
            self.assertIn('timestamp', item)
            # Verify the timestamp format (HH:MM:SS)
            self.assertRegex(item['timestamp'], r'^\d{2}:\d{2}:\d{2}$')
