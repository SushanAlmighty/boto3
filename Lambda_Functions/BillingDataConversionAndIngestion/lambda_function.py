import boto3
import io
import csv
import logging
import os

# Constants - database and credentials details, and currency conversion rates
currency_conversion_to_usd = {'USD': 1, 'CAD': 0.79, 'MXN': 0.05}
database_name = os.environ['database_name']
secret_store_arn = os.environ['secret_store_arn']
db_cluster_arn = os.environ['db_cluster_arn']

# boto3 client for s3 and rds
s3_client = boto3.client('s3')
rds_client = boto3.client('rds-data')

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Function to execute SQL statement
def execute_statement(sql_statement, sql_parameters):
    # Use RDS Data API to execute the SQL statement
    try:
        response = rds_client.execute_statement(
            secretArn=secret_store_arn,
            database=database_name,
            resourceArn=db_cluster_arn,
            sql=sql_statement,
            parameters=sql_parameters
        )
    except Exception as e:
        # If an error occurs while connecting to the database, log an error message
        logger.error(f"ERROR: Could not execute SQL statement: {e}")
        return None
    return response

# Function to process each record/row from the csv file
def process_record(record):
    id, company_name, country, city, product_line, item, bill_date, currency, bill_amount = record
    bill_amount = float(bill_amount)

    # Convert the bill amount to USD
    usd_amount = 0
    rate = currency_conversion_to_usd.get(currency)
    if rate:
        usd_amount = bill_amount * rate
    else:
        # If no conversion rate is found for the currency, log an info message
        logger.info(f"No rate found for currency: {currency}.")

    # print(f"ID: {id} currency: {currency} rate: {rate}")
    # Prepare SQL statement with placeholders for inserting record into the database
    sql_statement = ("INSERT INTO billing_data"
                     "(id, company_name, country, city, product_line, "
                     "item, bill_date, currency, bill_amount, bill_amount_usd) "
                     "VALUES(:id, :company_name, :country, :city, :product_line, "
                     ":item, :bill_date, :currency, :bill_amount, :amount_usd)"
                     )

    # Prepare parameters for SQL statement
    sql_parameters = [
        {'name':'id',  'value':{'stringValue': id}},
        {'name':'company_name',  'value':{'stringValue': company_name}},
        {'name':'country',  'value':{'stringValue': country}},
        {'name':'city',  'value':{'stringValue': city}},
        {'name':'product_line',  'value':{'stringValue': product_line}},
        {'name':'item',  'value':{'stringValue': item}},
        {'name':'bill_date',  'value':{'stringValue': bill_date}},
        {'name':'currency',  'value':{'stringValue': currency}},
        {'name':'bill_amount',  'value':{'doubleValue': bill_amount}},
        {'name':'amount_usd',  'value':{'doubleValue': usd_amount}}
    ]

    # Execute the SQL statement and log the response
    response = execute_statement(sql_statement, sql_parameters)
    logger.info(f"SQL execution response: {response}")


def lambda_handler(event, context):
    try:
        # Get the bucket name and object key/file name from the event
        bucket_name = event['Records'][0]['s3']['bucket']['name']
        s3_file = event['Records'][0]['s3']['object']['key']

        # Read the file from s3
        response = s3_client.get_object(Bucket=bucket_name, Key=s3_file)
        data = response['Body'].read().decode('utf-8')

        # Use the csv reader to process the CSV data
        csv_reader = csv.reader(io.StringIO(data))
        next(csv_reader)

        for record in csv_reader:
            # print(record)
            process_record(record)

        logger.info("Lambda has finished execution")
    except Exception as e:
        # If an unexpected error occurs,log an error message
        logger.error(f"ERROR: unexpected error: ")