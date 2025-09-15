import csv
import boto3
from datetime import datetime
import re
import json
import os

def get_international_taxes(valid_product_lines, billing_bucket, csv_file):
    try:
        raise Exception("API failure: International Taxes API is currently unavailable.")
    except Exception as e:
        sns = boto3.client('sns')
        sns_topic_arn = os.environ['SNS_TOPIC_ARN']
        message = f"Lambda function failed to reach international taxes API for {billing_bucket} bucket and file {csv_file}. Error: {e}"
        sns.publish(
            TopicArn=sns_topic_arn,
            Message=message,
            Subject="Lambda API Call Failure"
        )
        print("Published failure to sns topic.")
        raise e


def lambda_handler(event, context):

    # Initialize the s3 resource using boto3
    s3 = boto3.resource('s3')

    # Extract the bucket name and the CSV file name from the 'event' input
    message = json.loads(event['Records'][0]['body'])['Message']
    match = re.search("for '(.*?)' bucket and file '(.*?)'", message)
    if match:
        billing_bucket, csv_file = match.groups()
    else:
        print(f"Error parsing message: {message}.")
        return

    # Define the error bucket name
    error_bucket = os.environ['ERROR_BUCKET']

    # Define the processed bucket name
    processed_bucket = os.environ['PROCESSED_BUCKET']

    print(message, billing_bucket, csv_file)

    # Download the CSV file from S3, read the content, decode from bytes to string, and split the content by lines
    obj = s3.Object(billing_bucket, csv_file)
    data = obj.get()['Body'].read().decode('utf-8').splitlines()

    # Initialize a flag(error_found) to false. We'll set this flag to true in case we find any errors in the CSV file.
    error_found = False

    # Define valid product lines and valid currencies
    valid_product_lines = ['Bakery', 'Meat', 'Diary']
    valid_currencies = ['USD', 'MXN', 'CAD']

    # Read the CSV content line by line using Python's csv reader module. Ignore the header line(data[1:])
    for row in csv.reader(data[1:], delimiter=','):
        # print(f"{row}")

        # Extract the relevant fields from each row
        date = row[6]
        product_line = row[4]
        currency = row[7]
        bill_amount = float(row[8])

        # Check if the product line, bill_amount, currency are valid.
        # Also check if the is in the correct format('%Y-%m-%d')
        # If any of these checks fails, set the error_found flag to true and break the loop
        try:
            datetime.strptime(date, '%Y-%m-%d')
        except ValueError:
            error_found = True
            print(f"Error in record {row[0]}: incorrect date format")
            break

        if product_line not in valid_product_lines:
            error_found = True
            print(f"Error in record {row[0]}: invalid product line")
            break

        if currency not in valid_currencies:
            error_found = True
            print(f"Error in record {row[0]}: invalid currency")
            break

        if bill_amount < 0:
            error_found = True
            print(f"Error in record {row[0]}: bill amount is negative")
            break

    # If error is found, copy the CSV file to the error bucket and delete it from the original one.
    # If no error is found, return a success message.
    if error_found:
        copy_src = {'Bucket': billing_bucket, 'Key': csv_file}
        try:
            s3.Object(error_bucket, csv_file).copy_from(CopySource=copy_src)
            print(f"Copied {csv_file} from {billing_bucket} to {error_bucket}")
            s3.Object(billing_bucket, csv_file).delete()
            print(f"Deleted {csv_file} from {billing_bucket}")
        except Exception as e:
            print(f"Error while moving file: {e}")
    else:
        copy_src = {'Bucket': billing_bucket, 'Key': csv_file}
        try:
            s3.Object(processed_bucket, csv_file).copy_from(CopySource=copy_src)
            print(f"Copied {csv_file} from {billing_bucket} to {processed_bucket}")
            s3.Object(billing_bucket, csv_file).delete()
            print(f"Deleted {csv_file} from {billing_bucket}")
        except Exception as e:
            print(f"Error while moving file: {e}")