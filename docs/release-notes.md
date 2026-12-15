For full release notes, please visit the [GitHub Releases page](https://github.com/dynotx/liminal-orm/releases). Release versions follow [semantic versioning](https://semver.org/). This page will document migration steps needed for major and minor version changes.

## v5.3.0

[![github](https://img.shields.io/badge/github-v5.3.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/5.3.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/5.3.0.svg)](https://pypi.org/project/liminal-orm/5.3.0/)

### 🗒️ Summary

Liminal v5.3.0 adds support for SQLAlchemy 2.0 while maintaining backwards compatibility for SQLAlchemy 1.4. The new dependency range is (`sqlalchemy>=1.4.53,<3`).

- Internal ORM model (`BaseModel`, `BaseResultsModel`, mixins, and base tables) have had their columns migrated to SQLAlchemy 2.0 `Mapped` / `mapped_column` typing while maintaining full backwards compatibility for SQLAlchemy 1.4. For example:
```python
class User(BaseModel):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
```

- Liminal's declarative `Base` implements `__allow_unmapped__ = True`, ignoring non-`Mapped[]` annotations for columns. This allows users on SQLAlchemy 1.4 to continue annotating columns with `: SqlColumn = Column(...)`. However, this type annotation is no longer needed and newly generated schema files from `liminal generate-files` no longer produce the `: SqlColumn` annotation.

!!! warning "SQLAlchemy 1.4 Deprecation in Liminal v6"
    Liminal will remove SQLAlchemy 1.4 support in **Liminal v6**. A `FutureWarning` is emitted when Liminal users are using SQLAlchemy 1.4, and it is recommended to upgrade to SQLAlchemy 2.0 in your environment.

### 🚀 Upgrade Steps
1. Run `uv add liminal-orm@5.3.0` or `pip install liminal-orm==5.3.0` to upgrade.
2. If you are using SQLAlchemy 1.4, Liminal will continue to be compatible for you! However,it is recommended to upgrade to SQLAlchemy 2.0 in your environment. See the [SQLAlchemy 2.0 migration guide](https://docs.sqlalchemy.org/en/20/changelog/migration_20.html) for full details.


#### PRs
- PR [#289](https://github.com/dynotx/liminal-orm/pull/289): widens SQLAlchemy dependency to `<3` and adds SQLAlchemy 2.0 compatibility alongside 1.4.
- PR [#288](https://github.com/dynotx/liminal-orm/pull/288): upgrades the dev environment and internal ORM models to SQLAlchemy 2.0 `Mapped` / `mapped_column` typing.

## v5.2.0

[![github](https://img.shields.io/badge/github-v5.2.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/5.2.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/5.2.0.svg)](https://pypi.org/project/liminal-orm/5.2.0/)

### 🗒️ Summary

v5.2.0 release adds support for Benchling tenants with multiple registries. Previously, Liminal only supported tenants with one registry and raised an error if it found more than one. Now, the error still gets raised but prompts the user to configure the `registry_id` on the `BenchlingConnection`. Once this is configured, Liminal reads and writes become registry scoped for dropdowns and entity schemas, and organization scoped for results schemas.

If you have multiple registries, it is recommend to initialize Liminal separately for each one, so that each registry has its own directory to track it's own revisions and schemas.

This is a minor version upgrade since this is purely an addition of functionality and all current users with one registry are unaffected. If you have any issues or questions, reach out!

### 🚀 Upgrade Steps
1. Run `uv add liminal-orm@5.2.0` or `pip install liminal-orm==5.2.0` to upgrade. If your tenant has a single registry, you're done.
2. If your tenant has multiple registries, create a separate directory for each registry and run `liminal init` in each.
3. In each `liminal/env.py`, set `registry_id` on the `BenchlingConnection`. See the [BenchlingConnection reference](reference/benchling-connection.md).

#### PRs
- PR [#274](https://github.com/dynotx/liminal-orm/pull/274): adds support for multiple registries. Closes [#43](https://github.com/dynotx/liminal-orm/issues/43).


## v5.0.0

[![github](https://img.shields.io/badge/github-v5.0.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/5.0.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/5.0.0.svg)](https://pypi.org/project/liminal-orm/5.0.0/)

### 🗒️ Summary

v5.0.0 release fully migrates Liminal to the v3 Benchling API, a big milestone in Liminal's roadmap! This removes the dependencies on Benchling's internal API, and migrates the underlying and data models to match Benchling's v3 endpoints. Most notably, `BenchlingConnection` no longer should have `internal_api_admin_email` and `internal_api_admin_password` set. These properties are denoted as deprecated, and will be officially removed from the class in the v6 Liminal release.

With this release, the technical decision was made to maintain Liminal's interface, in order to limit the amount of breaking changes for users with existing schemas defined in code. This means that certain enums and properties in Liminal's interface may be different compared to Benchling's v3 API in some cases, but ultimately the functionality remains the same. Liminal was originally built on Benchling's v2 API and internal API. Benchling's v3 API endpoints have modfied the response shape and property names in some cases. After this Liminal v5 release has time to settle and Benchling's v3 API becomes more stable, the decision may be made to refactor Liminal's interface to mirror Benchling's v3 API 1-to-1. 

It is also important to note that Benchling's v3 API currently has strict Rate Limits. Each v3 endpoint is assigned a rate limit tier, and the List endpoints are limited to 50 requests per minute. The rate limit budget replenishes at roughly 0.8 requests per second, and any request that gets sent past the rate limit responds with a HTTP 429 Error. As a result, Liminal v5 commands with heavy endpoint usage may be slower than Liminal v4, especially for tenants with many schemas and dropodwns. As Benchling gathers usage statistics of v3 endpoints, this rate limit is likely to change.

### 🚀 Upgrade Steps
1. Run `uv add liminal-orm@5.1.0` or `pip install liminal-orm==5.1.0` to upgrade to the latest Liminal release.
2. Remove `internal_api_admin_email`, `internal_api_admin_password`, and `playwright_data_dir` from `BenchlingConnection` definitions.
3. Remove `use_internal_api` from `BenchlingService` definitions.
4. Run `liminal diff <benchling_tenant_name>` to test. (if you have any issues or questions, reach out!)

### ⛏️ Changes

#### Breaking Changes
  - `internal_api_admin_email` and `internal_api_admin_password` properties in `BenchlingConnection` have been removed. `use_internal_api` property in `BenchlingService` has also been removed. Liminal no longer connects the Benchling's internal API, so the authentication properties are no longer needed.
  - Benchling's v3 API currently is unable to set sequence constraints. The v3 API cannot differentiate between `bases (ignore case)` and `bases (exact match)`. This will have to be defined through the Benchling UI until this is supported in the v3 API.

#### Internal Changes
- Removed pre-v3 enums `BenchlingAPIFieldType`, `BenchlingFolderItemType`, `BenchlingSequenceType`.
- Removed `TagSchemaModel`, v2 `EntitySchemaModel`, and linked classes for pre-v3 data models.
- Updated `SchemaProperties` validation; setting invalid schema-specific properties will now raise an error.

#### Non-breaking Changes
- Removed `playwright`, `bs4`, `lxml`, and `requests` dependencies.
- Added new `UnarchiveDropdownOption` operation.

#### PRs
- PR [#243](https://github.com/dynotx/liminal-orm/pull/243): collection of bug fixes.
- PR [#242](https://github.com/dynotx/liminal-orm/pull/242): refactors and removes _v3 suffixes.
- PR [#241](https://github.com/dynotx/liminal-orm/pull/241): renames mapper function names.
- PR [#240](https://github.com/dynotx/liminal-orm/pull/240): updates documentation for v5.0.0 release.
- PR [#239](https://github.com/dynotx/liminal-orm/pull/239): removes unused dependencies.
- PR [#238](https://github.com/dynotx/liminal-orm/pull/238): removes all code that depended on Benchling's internal API.
- PR [#233](https://github.com/dynotx/liminal-orm/pull/233): migrates results schemas to the v3 API.
- PR [#232](https://github.com/dynotx/liminal-orm/pull/232): migrates entity schemas to the v3 API.
- PR [#213](https://github.com/dynotx/liminal-orm/pull/213): migrates dropdowns to the v3 API.
- PR [#236](https://github.com/dynotx/liminal-orm/pull/236): adds v3 API helpers (pagination, rate limiting, async task polling).


## v4.5.0

[![github](https://img.shields.io/badge/github-v4.5.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/4.5.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/4.5.0.svg)](https://pypi.org/project/liminal-orm/4.5.0/)

### 🗒️ Summary

v4.5.0 release adds support for using Liminal with Benchling tenants where SSO is required or optional. When SSO is enabled, Liminal can authenticate access to Benchling’s internal API with the user's credentials. Liminal uses Playwright, a widely used Python package for automating modern browsers, web testing, and scripting.

In your env.py file, internal_api_admin_email and internal_api_admin_password no longer need to be set in the BenchlingConnection class. If they are unset and SSO is required or optional in your Benchling tenant, Liminal will open a Playwright browser session and prompt the user to log into their SSO. After the user finishes logging in, Liminal will use the authenticated Benchling session to access Benchling’s internal API

- PR [#203](https://github.com/dynotx/liminal-orm/pull/203): support for Benchling SSO authentication.

### Upgrade Steps (Optional)

1.  If you have a Benchling tenant where SSO is required or optional and want to use the Playwright SSO login flow, remove the `internal_api_admin_email` and `internal_api_admin_password` properties from the BenchlingConnection class in your env.py file. 
2. Run `liminal current <benchling_tenant_name>` to test. Reach out if you have any issues or questions!

## v4.0.0

[![github](https://img.shields.io/badge/github-v4.0.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/4.0.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/4.0.0.svg)](https://pypi.org/project/liminal-orm/4.0.0/)

### 🗒️ Summary

The v4.0.0 brings the ability to define results schemas in code using Liminal. Results tables are used to capture experimental and assay data in lab notebooks. With a single command, you can define all of your results schemas as classes in your codebase using Liminal's framework. This enables a simple and strongly-typed way of accessing this data, and the ability to create custom validation rules for your results. For full details, check out the [results schemas](../reference/results-schemas) documentation! This release also adds functionality to the `liminal generate-files` command to allow for more flexibility (run `liminal generate-files --help` for full details). Support for deprecated features has been extended to the release of v5.0.0.

### Upgrade Steps

- PR [#133](https://github.com/dynotx/liminal-orm/pull/133): results schemas!

1. **Upgrade step**: Follow the getting started guide to [generate your results schema classes](../getting-started/synchronizing-results-schemas/).

## v3.2.0

[![github](https://img.shields.io/badge/github-v3.2.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/3.2.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/3.2.0.svg)](https://pypi.org/project/liminal-orm/3.2.0/)

### 🗒️ Summary

This release brings Liminal's CLI and logic closer to [Alembic's patterns](https://alembic.sqlalchemy.org/en/latest/api/commands.html), making it more familiar for users. It also fixes a couple bugs in a backwards compatible manner.

- Liminal now saves the tenant's revision_id within Benchling instead of tracking it locally within env.py. When a new migration is run, Liminal will save the 'remote' revision_id within a generated _liminal_remote schema.

- The `liminal current <ENV>` command now returns the revision_id from Benchling instead of the local env.py file. This is now the same pattern as Alembic.

- There is a new `liminal head <ENV>` command that returns the latest revision_id based on your local revision timeline in *versions/*. This is the same pattern as Alembic.

- `liminal autogenerate <ENV> '<message>'` is now `liminal revision <ENV> '<message>'`. This is now the same pattern as Alembic.

- Bug fixes with multi_relationship function and imports.

### Upgrade Steps

There are no upgrade steps for this release, but there are deprecation warnings that need to be resolved by the v4.0.0 release.

- The local `_CURRENT_REVISION_ID` variable is now longer used and should be deleted from your env.py file.

- The multi_relationship function arguments have changed, and should be updated accordingly. See the [multi_relationship](../reference/entity-schemas/#relationships-module) documentation for full details.

## v3.1.0

[![github](https://img.shields.io/badge/github-v3.1.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/3.1.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/3.1.0.svg)](https://pypi.org/project/liminal-orm/3.1.0/)

### 🗒️ Summary

This release adds the ability to define tenant-specific configuration flags for entity schemas. The goal of this is to reflect Benchling's tenant level configuration flags and propagate the logic across Liminal. We have started with the `schemas_enable_change_warehouse_name` flag. When set to `True`, this flag allows users to change the warehouse name of entity schemas and fields and migrate the changes to your tenants.

### Upgrade Steps

- PR [#120](https://github.com/dynotx/liminal-orm/pull/120): adds ability to define tenant-specific configuration flags for entity schemas.

1. **Upgrade step**: Remove the `warehouse_access` parameter from the `BenchlingConnection` object. Set the `config_flags` parameter on your `BenchlingConnection` object(s) to a `TenantConfigFlags` object. See documentation for [BenchlingConnection](../reference/benchling-connection) for full details.

## v3.0.0

[![github](https://img.shields.io/badge/github-v3.0.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/3.0.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/3.0.0.svg)](https://pypi.org/project/liminal-orm/3.0.0/)

### 🗒️ Summary

v3.0.0 release brings Liminal's coverage of entity schemas to 100% parity with Benchling, a big milestone in Liminal's roadmap!! Any property that can be defined on Entity Schemas in Benchling can now be defined and migrated through Liminal. With this release, user's will now be able to define unit aware fields and "Show bases in expanded view" in their Liminal models defined in code.

- `show_bases_in_expanded_view` has been added to the `SchemaProperties` parameters
<img width="968" alt="Screenshot 2025-02-20 at 8 26 34 AM" src="https://github.com/user-attachments/assets/b01fe696-6d6b-4f9e-9349-f577de3f6b29" />

***

- `unit_name` and `decimal_places` has been added to the `Column` parameters.
<img width="587" alt="Screenshot 2025-02-20 at 8 25 30 AM" src="https://github.com/user-attachments/assets/a4f6fe8c-652c-4fa0-89b0-abe45fa6d7a3" />

Next up are results schemas 🚀

### Upgrade Steps

- PR [#114](https://github.com/dynotx/liminal-orm/pull/114): adds ability to define unit aware fields for entity schema fields.
- PR [#113](https://github.com/dynotx/liminal-orm/pull/113): adds ability to define `show_bases_in_expanded_view` for entity schema fields.

1. **Upgrade step**: The guidance for migrating to v3.0.0 is after you've upgraded your liminal package to the latest version, regenerate your schemas defined in code using `liminal generate-files <benchling_tenant> -p [<write_path>]`. This will write your dropdown/schema files based on your Benchling tenant to a specified path, this time with the new properties that are now covered by Liminal. If you do not have many enitty schemas, it may be easier to manually update your schema files with the new properties. Note, you may have to comment out the schema/dropdown imports in your `env.py` file before generating the files since there may be some breaking changes to your current schema/dropdown files.

## v2.0.0

### 🗒️ Summary

v2.0.0 brings Liminal closer to reaching 100% parity with Benchling Entity Schemas. This release introduces the ability to define namesets, chip naming properties, and constraints on your Liminal entity schema models. Validation has also gone through a major change making it MUCH easier to define custom business logic as validation rules for entities. Now, users can use the `@liminal_validator` decorator to define validation functions within Liminal models. When TestSchema.validate() is run, these decorated functions are run on all queried entity rows from the Benchling warehouse, catching any `Exceptions` raised and returned a `BenchlingValidatorReport`.

- `constraint_fields`, `include_registry_id_in_chips`, `use_registry_id_as_label` added to SchemaProperties parameters. `__name_template__` can now be defined on Liminal models
<img width="1193" alt="Screenshot 2025-02-05 at 10 30 40 AM" src="https://github.com/user-attachments/assets/59d03096-8d95-46a5-b4d0-c18c01331363" />

***

- New pattern for defining validation rules

```python
from liminal.validation import ValidationSeverity, liminal_validator

class Pizza(BaseModel, CustomEntityMixin):
    ...

    @liminal_validator
    def cook_time_and_temp_validator(self) -> None:
        if self.cook_time is not None and self.cook_temp is None:
            raise ValueError("Cook temp is required if cook time is set")
        if self.cook_time is None and self.cook_temp is not None:
            raise ValueError("Cook time is required if cook temp is set")
```

Next release will aim to finish off coverage for Entity Schemas!

### Upgrade Steps

- PR [#88](https://github.com/dynotx/liminal-orm/pull/88): adds ability to defined name templates for entity schemas
- PR [#84](https://github.com/dynotx/liminal-orm/pull/84): adds ability to define chip naming for entity schemas
- PR [#82](https://github.com/dynotx/liminal-orm/pull/82): adds ability to define constraints for entity schemas.

1. **Upgrade step**: The guidance for migrating to v2.0.0 is to regenerate your schemas defined in code using `liminal generate-files <benchling_tenant> -p [<write_path>]`. This will recreate your dropdown/schema files, this time with the new properties covered by Liminal. If you do not have many enitty schemas, it may be easier to manually update your schema files with the new properties.

- PR [#68](https://github.com/dynotx/liminal-orm/pull/68): refactors how validators are done in Liminal using a decorator pattern. Refer to the [validators](https://dynotx.github.io/liminal-orm/reference/validators/) page for full details on implementation.

2. **Upgrade step**: If you don't have validators defined, no action is needed! Otherwise, you will need to manually refactor your validators to use the new pattern.

## v1.1.0

[![github](https://img.shields.io/badge/github-v1.1.0-blue)](https://github.com/dynotx/liminal-orm/releases/tag/1.1.0) [![pypi](https://img.shields.io/pypi/v/liminal-orm/1.1.0.svg)](https://pypi.org/project/liminal-orm/1.1.0/)

### Upgrade Steps

- PR [#64](https://github.com/dynotx/liminal-orm/pull/64): makes query function optional in schema classes.
    - Remove query functions from schema classes, unless you have custom logic.
- PR [#72](https://github.com/dynotx/liminal-orm/pull/72): block warehouse name changes to operations.
    - BenchlingConnetion now takes in `warehouse_access` parameter. If you do not have warehouse access on your Benchling tenant, set this to `False`.
- PR [#53](https://github.com/dynotx/liminal-orm/pull/53): move field wh name to base field props.
    - Update historical revision files with changed operation signatures.

    ```python
    # Replace UpdateEntitySchemaName with...
    UpdateEntitySchema('old_warehouse_name', 
        BaseSchemaProperties(warehouse_name='new_warehouse_name'))

    # Replace UpdateEntitySchemaFieldName with...
    UpdateEntitySchemaField('entity_schema_warehouse_name', 
        'field_warehouse_name', 
        BaseFieldProperties(warehouse_name='new_warehouse_name'))

    # CreateEntitySchemaField no longer takes wh_field_name as a parameter. 
    # Now gets passed in via BaseFieldProperties.
    CreateEntitySchemaField('entity_schema_warehouse_name', 
        BaseFieldProperties(warehouse_name='new_warehouse_name', ...))

    # CreateEntitySchema takes in a list of fields instead of dict[str, Benchling FieldProperties]
    CreateEntitySchema(BaseSchemaProperties(...), [BaseFieldProperties(...), ...])
    ```

- PR [#63](https://github.com/dynotx/liminal-orm/pull/63): numpy and pandas version tightening.
    - numpy = “^1.23.5”
    - pandas = ">=1.5.3" --> “^1.5.3"
