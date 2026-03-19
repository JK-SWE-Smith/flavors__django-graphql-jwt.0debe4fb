import graphql


import graphql


def get_root_type(info):
    """TODO: Implement this function"""
    schema = info.schema
    parent_type = info.parent_type
    
    if parent_type == schema.query_type:
        return schema.query_type
    elif parent_type == schema.mutation_type:
        return schema.mutation_type
    elif parent_type == schema.subscription_type:
        return schema.subscription_type
    
    return None
