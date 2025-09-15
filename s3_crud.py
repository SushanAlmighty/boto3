from dotenv import load_dotenv
import boto3
import os

load_dotenv()

def main():

    # Instantiate boto3 resource for s3
    s3 = boto3.resource('s3')
    bucket_name = os.environ['BUCKET_NAME']

    # Check if bucket exists. If not, create it.
    all_my_buckets =[bucket.name for bucket in s3.buckets.all()]

    if bucket_name not in all_my_buckets:
        print(f"{bucket_name} does not exist. Creating now...")
        s3.create_bucket(Bucket=bucket_name)
        print(f"{bucket_name} bucket has been created.")
    else:
        print(f"{bucket_name} already exists. No need to create new one.")


    file_1 = "data/file1.txt"
    file_2 = "data/file2.txt"

    # Upload file1 to s3 bucket
    s3.Bucket(bucket_name).upload_file(Filename=file_1, Key=file_1)

    # Read file1 from s3 bucket
    obj = s3.Object(bucket_name, file_1)
    body = obj.get()['Body'].read()

    print("File content: \n", body, "\n")

    # Update file1 with file2 content
    s3.Object(bucket_name, file_1).put(Body=open(file_2, 'rb'))

    # Read updated file1 content from s3 bucket
    obj = s3.Object(bucket_name, file_1)
    body = obj.get()['Body'].read().decode('utf-8').splitlines()

    print("Updated file content: \n", body, "\n")

    # Delete file1 from s3 bucket
    s3.Object(bucket_name, file_1).delete()
    print("File deleted successfully.")

    # Delete the bucket
    bucket = s3.Bucket(bucket_name)
    bucket.delete()
    print("Bucket deleted successfully.")

if __name__ == "__main__":
    main()