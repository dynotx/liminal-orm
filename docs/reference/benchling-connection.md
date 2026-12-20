## BenchlingConnection: [class](https://github.com/dynotx/liminal-orm/blob/main/liminal/connection/benchling_connection.py)

The `BenchlingConnection` class is used to define the connection information for a particular Benchling tenant. The BenchlingConnection class is defined in your `env.py` file and it also used to create a BenchlingService object. In the `env.py` file, the api_client is required for the BenchlingConnection object in orderto be used in the migration service. The BenchlingService can be imported from the liminal pacakage and be used to connect to [Benchling's SDK](https://docs.benchling.com/docs/getting-started-with-the-sdk) and/or Postgres warehouse.

```python
# Example BenchlingConnection definition
from liminal.connection import BenchlingConnection, TenantConfigFlags

# It is highly recommended to use a secrets manager to store your credentials.
connection = BenchlingConnection(
    tenant_name="pizzahouse-prod",
    tenant_alias="prod",
    api_client_id="my-secret-api-client-id",
    api_client_secret="my-secret-api-client-secret",
    warehouse_connection_string="my-warehouse-connection-string",
    config_flags=TenantConfigFlags()
)
```

### Parameters

- **tenant_name: str**

    The name of the tenant. ex: {tenant_name}.benchling.com

- **tenant_alias: Optional[str] = None**

    The alias of the tenant name. This is optional and is used as an alternate value when using the Liminal CLI

- **api_client_id: Optional[str] = None**

    The id of the API client.

- **api_client_secret: Optional[str] = None**

    The secret of the API client.

- **warehouse_connection_string: Optional[str] = None**

    The connection string for the warehouse.

    !!! note
        Starting in SQLAlchemy 2.1, bare `postgresql://` prefixes default to `psycopg` (v3) instead of `psycopg2`. Unless an explicit driver is specified (ex: `postgresql+psycopg://`), Liminal will automatically default the connection string to `postgresql+psycopg2`.

- **fieldsets: bool = False**

    Whether your Benchling tenant has access to fieldsets.

- **registry_id: Optional[str] = None**

    The API id of the registry to scope this connection to, for example `src_abc123`. Only needed when the tenant has more than one registry. When set, Liminal reads and writes only the entity schemas and dropdowns in that registry, and the results schemas owned by the registry's organization. For a tenant with multiple registries and no `registry_id` set, Liminal raises an error in `BenchlingService`.

    !!! tip
        For a tenant with several registries, create a separate Liminal directory (`env.py` and `versions/`) for each registry, with one `BenchlingConnection` per tenant+registry combination with respective `registry_id` defined. Each registry then keeps its own revision history in its own `liminal/versions` directory.

- **config_flags: TenantConfigFlags = TenantConfigFlags()**

    Set of config flags that are configured on the tenant level, that defines specific features of the tenant. These can be updated on Benchling's end by contacting their support team.

    !!! note
        The `config_flags` parameter can be set as a dictionary of config flags or as a TenantConfigFlags object. The dictionary will be converted to a TenantConfigFlags object by Pydantic.

### TenantConfigFlags

Set of config flags that are configured on the tenant level. These can be updated on Benchling's end by contacting their support team.
Ask Benchling support to give you the full export of these flags.

- **schemas_enable_change_warehouse_name: bool = False**

    If set to False (default behavior), operations will raise an error at the validation step if the warehouse name is tried to be updated. If set to True, allows renaming schema and field warehouse names for all schema admins.

    !!! note
        Liminal assumes the Benchling generated warehouse names to be `to_snake_case(name)`.
