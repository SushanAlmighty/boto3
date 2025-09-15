import boto3

def lambda_handler(event, context):
    ec2 = boto3.resource('ec2')

    for elastic_ip in ec2.vpc_addresses.all():
        # print(elastic_ip)
        if elastic_ip.instance_id is None:
            print(f"No association for elastic IP: {elastic_ip}. Releasing...")
            elastic_ip.release()

    return {
        'statusCode': 200,
        'body': 'Processed elastic IPs.'
    }
