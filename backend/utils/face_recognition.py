"""
Face Recognition Utility
Handles face encoding extraction and matching for attendance system
Using DeepFace library for easier installation and deployment
"""

import base64
import io
import json
import logging
import os
import tempfile
from typing import Optional, Tuple, List

logger = logging.getLogger(__name__)

# Try to import optional dependencies
FACE_RECOGNITION_AVAILABLE = False
NUMPY_AVAILABLE = False
PIL_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    logger.warning("numpy not available")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    logger.warning("Pillow not available")

try:
    from deepface import DeepFace
    FACE_RECOGNITION_AVAILABLE = True
    logger.info("DeepFace library loaded successfully")
except ImportError as e:
    logger.warning(f"DeepFace not available: {e}")
    logger.warning("Running in DEVELOPMENT MODE - face recognition disabled")

# Check if face recognition is enabled (can be disabled via env var)
FACE_RECOGNITION_ENABLED = os.getenv('FACE_RECOGNITION_ENABLED', 'true').lower() == 'true'

if not FACE_RECOGNITION_AVAILABLE:
    FACE_RECOGNITION_ENABLED = False
    logger.warning("Face recognition disabled: dependencies not installed")
elif not FACE_RECOGNITION_ENABLED:
    logger.info("Face recognition disabled via environment variable")


class FaceRecognitionService:
    """Service for face recognition operations using DeepFace"""
    
    # Configuration
    FACE_MATCH_THRESHOLD = 0.6  # Distance threshold for face matching
    MODEL = 'Facenet'  # Options: VGG-Face, Facenet, Facenet512, OpenFace, DeepFace, DeepID, ArcFace, Dlib, SFace
    DETECTOR = 'opencv'  # Options: opencv, ssd, dlib, mtcnn, retinaface
    # Facenet produces 128-d embeddings, fast and accurate
    
    @staticmethod
    def extract_face_encoding(face_image_base64: str) -> Tuple[bool, Optional[str], str]:
        """
        Extract face encoding from base64 encoded image using DeepFace
        
        Args:
            face_image_base64: Base64 encoded image string (without data:image prefix)
            
        Returns:
            Tuple of (success, encoding_json, error_message)
            - success: True if encoding extracted successfully
            - encoding_json: JSON string of face embedding array
            - error_message: Error description if failed
        """
        # Development mode: return mock encoding
        if not FACE_RECOGNITION_ENABLED:
            logger.info("DEVELOPMENT MODE: Returning mock face encoding")
            mock_encoding = [0.1] * 128  # Mock 128-dimensional encoding
            return True, json.dumps(mock_encoding), ""
        
        temp_file = None
        try:
            # Decode base64 image
            image_data = base64.b64decode(face_image_base64)
            
            # Save to temporary file (DeepFace works with file paths)
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
            temp_file.write(image_data)
            temp_file.close()
            
            # Extract face embedding using DeepFace
            # Try with enforce_detection first, then retry without if it fails
            try:
                result = DeepFace.represent(
                    img_path=temp_file.name,
                    model_name=FaceRecognitionService.MODEL,
                    detector_backend=FaceRecognitionService.DETECTOR,
                    enforce_detection=True  # Strict detection first
                )
            except ValueError as e:
                # If strict detection fails, try with more lenient settings
                logger.info("Strict detection failed, trying with lenient settings...")
                try:
                    result = DeepFace.represent(
                        img_path=temp_file.name,
                        model_name=FaceRecognitionService.MODEL,
                        detector_backend='opencv',  # More lenient detector
                        enforce_detection=False  # Don't enforce strict detection
                    )
                except Exception as e2:
                    logger.warning(f"Lenient detection also failed: {e2}")
                    raise e  # Raise original error
            
            # DeepFace returns a list of face embeddings (one per detected face)
            if not result or len(result) == 0:
                logger.warning("No face detected in the image")
                return False, None, "No face detected. Tips: 1) Ensure good lighting, 2) Face camera directly, 3) Remove glasses/mask, 4) Move closer to camera."
            
            if len(result) > 1:
                logger.warning(f"Multiple faces detected: {len(result)}")
                return False, None, f"Multiple faces detected ({len(result)}). Please ensure only one person is in the image."
            
            # Get the embedding (it's already a list of floats)
            embedding = result[0]['embedding']
            encoding_json = json.dumps(embedding)
            
            logger.info(f"Face embedding extracted successfully ({len(embedding)} dimensions)")
            return True, encoding_json, ""
            
        except ValueError as e:
            # DeepFace raises ValueError when no face is detected
            error_msg = str(e)
            if 'Face could not be detected' in error_msg or 'Detected face shape' in error_msg:
                logger.warning(f"Face detection failed: {error_msg}")
                return False, None, "No face detected. Please try: 1) Better lighting, 2) Face the camera directly, 3) Remove glasses/mask if any, 4) Move closer to camera."
            else:
                logger.error(f"Face detection error: {e}")
                return False, None, f"Face detection failed: {error_msg}"
        
        except base64.binascii.Error as e:
            logger.error(f"Invalid base64 encoding: {e}")
            return False, None, "Invalid image format. Please upload a valid image."
        
        except Exception as e:
            logger.error(f"Face encoding extraction error: {e}")
            return False, None, f"Failed to process image: {str(e)}"
        
        finally:
            # Clean up temporary file
            if temp_file and os.path.exists(temp_file.name):
                try:
                    os.unlink(temp_file.name)
                except:
                    pass
    
    @staticmethod
    def compare_faces(stored_encoding_json: str, 
                     new_encoding_json: str, 
                     tolerance: Optional[float] = None) -> Tuple[bool, float]:
        """
        Compare two face encodings to check if they match using cosine similarity
        
        Args:
            stored_encoding_json: JSON string of stored face encoding
            new_encoding_json: JSON string of new face encoding to compare
            tolerance: Match threshold (default: 0.6, lower distance = better match)
            
        Returns:
            Tuple of (is_match, distance)
            - is_match: True if faces match within tolerance
            - distance: Numerical distance between faces (lower is better match)
        """
        # Development mode: always return match
        if not FACE_RECOGNITION_ENABLED:
            logger.info("DEVELOPMENT MODE: Returning mock face match")
            return True, 0.3  # Mock distance within tolerance
        
        try:
            if not NUMPY_AVAILABLE:
                logger.error("numpy not available for face comparison")
                return False, 1.0
            
            if tolerance is None:
                tolerance = FaceRecognitionService.FACE_MATCH_THRESHOLD
            
            # Parse JSON encodings
            import numpy as np
            stored_encoding = np.array(json.loads(stored_encoding_json))
            new_encoding = np.array(json.loads(new_encoding_json))
            
            # Calculate cosine distance (used by DeepFace)
            # Cosine distance = 1 - cosine similarity
            from scipy.spatial.distance import cosine
            distance = cosine(stored_encoding, new_encoding)
            
            # Check if match
            is_match = distance <= tolerance
            
            logger.info(f"Face comparison: match={is_match}, distance={distance:.4f}, tolerance={tolerance}")
            return is_match, float(distance)
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON encoding: {e}")
            return False, 1.0
        
        except Exception as e:
            logger.error(f"Face comparison error: {e}")
            return False, 1.0
    
    @staticmethod
    def validate_face_image(face_image_base64: str) -> Tuple[bool, str]:
        """
        Validate face image before processing
        
        Args:
            face_image_base64: Base64 encoded image string
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Check if base64 is valid
            if not face_image_base64:
                return False, "Image data is empty"
            
            # Remove data URI prefix if present
            if face_image_base64.startswith('data:image'):
                face_image_base64 = face_image_base64.split(',')[1]
            
            # Decode image
            try:
                image_data = base64.b64decode(face_image_base64)
            except Exception as e:
                return False, f"Invalid base64 encoding: {str(e)}"
            
            # Check file size (max 5MB)
            max_size = 5 * 1024 * 1024  # 5MB
            if len(image_data) > max_size:
                return False, f"Image too large. Maximum size is 5MB, got {len(image_data) / 1024 / 1024:.2f}MB"
            
            # Basic validation passed
            if len(image_data) < 100:
                return False, "Image data too small to be valid"
            
            # Development mode: skip PIL validation if not available
            if not PIL_AVAILABLE:
                logger.info("DEVELOPMENT MODE: Basic image validation only (PIL not available)")
                return True, ""
            
            # Open and validate image with PIL
            from PIL import Image
            image = Image.open(io.BytesIO(image_data))
            
            # Check image dimensions (min 200x200, max 4000x4000)
            width, height = image.size
            if width < 200 or height < 200:
                return False, f"Image too small. Minimum dimensions are 200x200 pixels, got {width}x{height}"
            
            if width > 4000 or height > 4000:
                return False, f"Image too large. Maximum dimensions are 4000x4000 pixels, got {width}x{height}"
            
            # Check image format
            valid_formats = ['JPEG', 'JPG', 'PNG', 'BMP']
            if image.format not in valid_formats:
                return False, f"Invalid image format. Supported formats: {', '.join(valid_formats)}, got {image.format}"
            
            logger.info(f"Image validated: {width}x{height}, {image.format}")
            return True, ""
            
        except Exception as e:
            logger.error(f"Image validation error: {e}")
            return False, f"Invalid image: {str(e)}"
    
    @staticmethod
    def find_best_match(face_encoding_json: str, 
                       stored_encodings: List[Tuple[str, str]], 
                       tolerance: Optional[float] = None) -> Tuple[Optional[str], float]:
        """
        Find the best matching face from a list of stored encodings
        
        Args:
            face_encoding_json: JSON string of face encoding to match
            stored_encodings: List of tuples (student_id, encoding_json)
            tolerance: Match threshold
            
        Returns:
            Tuple of (best_match_student_id, distance)
            - best_match_student_id: Student ID of best match, or None if no match
            - distance: Distance of best match
        """
        # Development mode: return first student
        if not FACE_RECOGNITION_ENABLED:
            if stored_encodings:
                logger.info(f"DEVELOPMENT MODE: Returning first student as match: {stored_encodings[0][0]}")
                return stored_encodings[0][0], 0.3
            return None, 1.0
        
        try:
            if tolerance is None:
                tolerance = FaceRecognitionService.FACE_MATCH_THRESHOLD
            
            if not stored_encodings:
                logger.warning("No stored encodings to compare against")
                return None, 1.0
            
            # Parse the face encoding to match
            face_encoding = np.array(json.loads(face_encoding_json))
            
            # Calculate distances to all stored encodings
            from scipy.spatial.distance import cosine
            
            best_match_id = None
            best_distance = 1.0
            
            for student_id, encoding_json in stored_encodings:
                try:
                    stored_encoding = np.array(json.loads(encoding_json))
                    distance = cosine(face_encoding, stored_encoding)
                    
                    if distance < best_distance:
                        best_distance = distance
                        best_match_id = student_id
                        
                except Exception as e:
                    logger.warning(f"Skipping invalid encoding for {student_id}: {e}")
            
            # Check if best match is within tolerance
            if best_match_id and best_distance <= tolerance:
                logger.info(f"Best match found: {best_match_id} (distance: {best_distance:.4f})")
                return best_match_id, best_distance
            else:
                logger.info(f"No match found. Best distance was {best_distance:.4f} (threshold: {tolerance})")
                return None, best_distance
            
        except Exception as e:
            logger.error(f"Best match search error: {e}")
            return None, 1.0


# Convenience functions for backward compatibility
def extract_face_encoding(face_image_base64: str) -> Tuple[bool, Optional[str], str]:
    """Extract face encoding from base64 image"""
    return FaceRecognitionService.extract_face_encoding(face_image_base64)


def compare_faces(stored_encoding_json: str, new_encoding_json: str, tolerance: float = 0.6) -> Tuple[bool, float]:
    """Compare two face encodings"""
    return FaceRecognitionService.compare_faces(stored_encoding_json, new_encoding_json, tolerance)


def validate_face_image(face_image_base64: str) -> Tuple[bool, str]:
    """Validate face image"""
    return FaceRecognitionService.validate_face_image(face_image_base64)
