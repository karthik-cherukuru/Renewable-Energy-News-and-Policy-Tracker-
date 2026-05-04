import boto3
import os
import mimetypes

s3 = boto3.client('s3')
BUCKET = "renewable-energy-frontend-20260503172500446600000001"

def upload_dir(path):
    for root, dirs, files in os.walk(path):
        for file in files:
            local_path = os.path.join(root, file)
            s3_path = os.path.relpath(local_path, path).replace('\\', '/')
            
            content_type = mimetypes.guess_type(local_path)[0]
            if content_type is None:
                content_type = 'application/octet-stream'
                
            print(f"Uploading {local_path} to s3://{BUCKET}/{s3_path} [{content_type}]")
            s3.upload_file(
                local_path, 
                BUCKET, 
                s3_path,
                ExtraArgs={'ContentType': content_type}
            )

if __name__ == "__main__":
    mimetypes.add_type('application/javascript', '.js')
    mimetypes.add_type('text/css', '.css')
    upload_dir('dist')
    print("Upload complete!")
