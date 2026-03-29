from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.http import Http404
import logging

from .models import User
from .validators import (
    APIValidationError, 
    validate_coordinates, 
    validate_service_radius, 
    validate_user_name,
    validate_user_id,
    validate_partial_update_data
)

logger = logging.getLogger(__name__)


class UserListView(APIView):
    """Handle GET /users and POST /users"""
    
    def get(self, request):
        """Get all users"""
        try:
            users = User.objects.all()
            user_data = [user.to_dict() for user in users]
            return Response({'users': user_data})
        except Exception as e:
            logger.error(f"Error retrieving users: {str(e)}")
            return Response(
                {'error': 'Internal server error occurred while retrieving users'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def post(self, request):
        """Add a new user"""
        try:
            data = request.data
            
            # Validate required fields presence
            required_fields = ['name', 'lat', 'lon', 'service_radius']
            missing_fields = [field for field in required_fields if field not in data]
            if missing_fields:
                return Response(
                    {'error': f'Missing required fields: {", ".join(missing_fields)}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate each field
            name = validate_user_name(data['name'])
            lat, lon = validate_coordinates(data['lat'], data['lon'])
            service_radius = validate_service_radius(data['service_radius'])
            
            # Create user with transaction to ensure atomicity
            with transaction.atomic():
                user = User.objects.create(
                    name=name,
                    lat=lat,
                    lon=lon,
                    service_radius=service_radius
                )
            
            return Response(
                {'message': 'User added successfully', 'user_id': user.id}, 
                status=status.HTTP_201_CREATED
            )
                
        except APIValidationError as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except IntegrityError as e:
            logger.warning(f"Integrity error creating user: {str(e)}")
            return Response(
                {'error': 'User with this name already exists'}, 
                status=status.HTTP_409_CONFLICT
            )
        except DjangoValidationError as e:
            return Response(
                {'error': f'Validation error: {str(e)}'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Unexpected error creating user: {str(e)}")
            return Response(
                {'error': 'Internal server error occurred while creating user'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserDetailView(APIView):
    """Handle GET /users/<id>, PATCH /users/<id>, DELETE /users/<id>"""
    
    def get(self, request, user_id):
        """Get user by ID"""
        try:
            # Validate user ID
            validated_user_id = validate_user_id(user_id)
            user = get_object_or_404(User, id=validated_user_id)
            return Response(user.to_dict())
        except APIValidationError as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Http404:
            return Response(
                {'error': f'User with ID {user_id} not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Error retrieving user {user_id}: {str(e)}")
            return Response(
                {'error': 'Internal server error occurred while retrieving user'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def patch(self, request, user_id):
        """Update user"""
        try:
            # Validate user ID
            validated_user_id = validate_user_id(user_id)
            user = get_object_or_404(User, id=validated_user_id)
            
            # Validate update data
            validated_data = validate_partial_update_data(request.data)
            
            # Apply updates with transaction
            with transaction.atomic():
                for field, value in validated_data.items():
                    setattr(user, field, value)
                
                user.save()  # This will trigger model validation
                
                return Response({
                    'message': 'User updated successfully',
                    'user': user.to_dict()
                })
                
        except APIValidationError as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Http404:
            return Response(
                {'error': f'User with ID {user_id} not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except IntegrityError as e:
            logger.warning(f"Integrity error updating user {user_id}: {str(e)}")
            return Response(
                {'error': 'Update failed: name already exists'}, 
                status=status.HTTP_409_CONFLICT
            )
        except DjangoValidationError as e:
            return Response(
                {'error': f'Validation error: {str(e)}'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Unexpected error updating user {user_id}: {str(e)}")
            return Response(
                {'error': 'Internal server error occurred while updating user'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def delete(self, request, user_id):
        """Delete user"""
        try:
            # Validate user ID
            validated_user_id = validate_user_id(user_id)
            user = get_object_or_404(User, id=validated_user_id)
            
            user_name = user.name
            user.delete()
            
            return Response({
                'message': f'User "{user_name}" deleted successfully'
            })
            
        except APIValidationError as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Http404:
            return Response(
                {'error': f'User with ID {user_id} not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Unexpected error deleting user {user_id}: {str(e)}")
            return Response(
                {'error': 'Internal server error occurred while deleting user'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserSearchView(APIView):
    """Handle GET /search?lat=<lat>&lon=<lon>"""
    
    def get(self, request):
        """Search for nearby users"""
        try:
            lat_param = request.query_params.get('lat')
            lon_param = request.query_params.get('lon')
            
            # Check for missing parameters
            missing_params = []
            if lat_param is None:
                missing_params.append('lat')
            if lon_param is None:
                missing_params.append('lon')
                
            if missing_params:
                return Response(
                    {'error': f'Missing required query parameters: {", ".join(missing_params)}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate coordinates
            lat, lon = validate_coordinates(lat_param, lon_param)
            
            # Search for nearby users
            nearby_users = User.search_nearby(lat, lon)
            user_data = [user.to_dict() for user in nearby_users]
            
            return Response({
                'nearby_users': user_data,
                'total_found': len(user_data),
                'search_coordinates': {'lat': lat, 'lon': lon}
            })
            
        except APIValidationError as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Unexpected error in user search: {str(e)}")
            return Response(
                {'error': 'Internal server error occurred while searching for users'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )