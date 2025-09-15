from dotenv import load_dotenv
import boto3
import time

load_dotenv()

def main():
    
    # Instantiate a boto3 client for RDS
    rds = boto3.client('rds')

    # User defined variables
    username = os.environ['USERNAME']
    password = os.environ['PASSWORD']
    db_subnet_group = os.environ['DB_SUBNET_GROUP']
    db_cluster_id = os.environ['DB_CLUSTER_ID']

    # Create the DB cluster
    try:
        response = rds.describe_db_clusters(DBClusterIdentifier=db_cluster_id)
        print(f"The DB cluster named '{db_cluster_id}' already exists.")
    except rds.exceptions.DBClusterNotFoundFault:
        response = rds.create_db_cluster(
            Engine='aurora-mysql',
            EngineVersion='8.0.mysql_aurora.3.08.2',
            DBClusterIdentifier=db_cluster_id,
            MasterUsername=username,
            MasterUserPassword=password,
            DatabaseName='skdb0403',
            DBSubnetGroupName=db_subnet_group,
            BackupRetentionPeriod=7,
            # StorageType='False',
            EngineMode="provisioned",
            ServerlessV2ScalingConfiguration={
                 "MinCapacity": 0,
                 "MaxCapacity": 1,
                 "SecondsUntilAutoPause": 300
             },
            EnableHttpEndpoint=True,
        )
        print(f"The DB cluster named '{db_cluster_id}' has been initiated successfully.")

    # Wait for the DB cluster to become available
    while True:
        response = rds.describe_db_clusters(DBClusterIdentifier=db_cluster_id)
        status = response['DBClusters'][0]['Status']
        print(f"Current status of the DB cluster '{db_cluster_id}': {status}")
        if status == 'available':
            break

        print("Waiting for the DB cluster to become available...")
        time.sleep(10)

    # Modify the DB cluster. Update the scaling configuration for the cluster

    response = rds.modify_db_cluster(
        DBClusterIdentifier=db_cluster_id,
        ServerlessV2ScalingConfiguration={
            "MinCapacity": 0,
            "MaxCapacity": 2,
            "SecondsUntilAutoPause": 600
        },
    )
    print(f"Updated the scaling configuration for DB cluster '{db_cluster_id}'.")

    # Delete the DB cluster
    response = rds.delete_db_cluster(
        DBClusterIdentifier=db_cluster_id,
        SkipFinalSnapshot=True
    )

    print(f"The '{db_cluster_id}' is being deleted.")    

if __name__ == "__main__":
    main()