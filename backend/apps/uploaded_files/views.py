import os
import uuid
import hashlib
from rest_framework import viewsets, status
from rest_framework.response import Response
from django.conf import settings
from .models import UploadedFile
from .serializers import UploadedFileSerializer
from .tasks import process_uploaded_file

class UploadedFileViewSet(viewsets.ModelViewSet):
    queryset = UploadedFile.objects.all()
    serializer_class = UploadedFileSerializer

    def create(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        file_type = request.data.get('file_type')

        if not file_obj or not file_type:
            return Response(
                {"error": "Missing 'file' or 'file_type' in payload."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if file_type not in ['LOAN_MASTER', 'BANK_STATEMENT']:
            return Response(
                {"error": "Invalid 'file_type'. Must be LOAN_MASTER or BANK_STATEMENT."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Ensure upload folder exists
        upload_dir = os.path.join(settings.BASE_DIR, 'media', 'uploads')
        os.makedirs(upload_dir, exist_ok=True)

        # Save the file temporarily
        temp_filename = f"{str(uuid.uuid4())}_{file_obj.name}"
        temp_file_path = os.path.join(upload_dir, temp_filename)

        sha256_hash = hashlib.sha256()
        try:
            with open(temp_file_path, 'wb+') as temp_file:
                for chunk in file_obj.chunks():
                    temp_file.write(chunk)
                    sha256_hash.update(chunk)
        except Exception as e:
            return Response(
                {"error": f"Failed to write file to disk: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        file_hash = sha256_hash.hexdigest()

        # Check for duplicate hashes to prevent redundant processing
        if UploadedFile.objects.filter(file_hash=file_hash).exists():
            try:
                os.remove(temp_file_path)
            except:
                pass
            return Response(
                {"error": "A file with the identical content has already been uploaded and processed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create record in database
        uploaded_file = UploadedFile.objects.create(
            filename=file_obj.name,
            file_type=file_type,
            file_hash=file_hash,
            upload_status='PENDING',
            uploaded_by=request.user if request.user and request.user.is_authenticated else None
        )

        try:
            # Trigger our background task synchronously
            process_uploaded_file(uploaded_file.id, temp_file_path)
            
            # Reload from database to capture final processing results
            uploaded_file.refresh_from_db()
            
            serializer = self.get_serializer(uploaded_file)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            uploaded_file.upload_status = 'FAILED'
            uploaded_file.validation_report = {"fatal_error": f"Internal execution failed: {str(e)}"}
            uploaded_file.save()
            
            serializer = self.get_serializer(uploaded_file)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
