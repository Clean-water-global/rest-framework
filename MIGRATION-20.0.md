# Odoo 20.0 ports

This maintenance branch is based on [OCA/rest-framework at 2a2da139d](https://github.com/OCA/rest-framework/tree/2a2da139d0f9fcc9c730e4eb04d864994bbd5d5c).
The original copyright notices and module licenses apply.

The 20.0 branch contained disabled copies of FastAPI and Extendable. This fork
enables both and provides the Extendable and JWT integrations. Install
`endpoint_route_handler` from the web-api fork. The JWT integration also needs
`auth_jwt` from the server-auth fork.

The dispatcher uses the Odoo 20 HTTP router and resolves the endpoint root
before dispatch. For multi-database setups, select an allowed database via
the session or the native `X-Odoo-Database` header. The old global request
patch is gone. Endpoint permissions use `ir.access` with the authenticated
partner in the access cache key. The `_fastapi_partner_authenticated` hook
lets client modules implement their language negotiation separately.
JWT users, public requests and the partner hook resolve HTTP language
ranges to installed Odoo locales before using them. An unsupported header
does not overwrite a stored language.

## Source revisions

| Module | Original source | Version in this fork |
| --- | --- | --- |
| `extendable` | [JochenVanSeveren/rest-framework at bca544b79](https://github.com/JochenVanSeveren/rest-framework/tree/bca544b794fc6b3414fa30f4063e1a8213f4c13f/extendable) | 20.0.1.0.1 |
| `extendable_fastapi` | [JochenVanSeveren/rest-framework at bca544b79](https://github.com/JochenVanSeveren/rest-framework/tree/bca544b794fc6b3414fa30f4063e1a8213f4c13f/extendable_fastapi) | 20.0.1.0.0 |
| `fastapi` | [OCA/rest-framework at 717640000](https://github.com/OCA/rest-framework/tree/71764000036fdbd7f123913312e43ab9b4af3c89/fastapi) | 20.0.1.0.0 |
| `fastapi_auth_jwt` | [JochenVanSeveren/rest-framework at bca544b79](https://github.com/JochenVanSeveren/rest-framework/tree/bca544b794fc6b3414fa30f4063e1a8213f4c13f/fastapi_auth_jwt) | 20.0.1.0.0 |

On Python 3.14, the registry keeps the original schema annotations when
Odoo rebuilds its models. Creating an analytic plan while a date is frozen
therefore keeps the same date type for API validation.

## Verification

Use a disposable Odoo 20 database with demo records and the required repositories on the add-ons path. Run the module tests after installation.

```sh
odoo-bin -d oca_test --with-demo -i fastapi,extendable,extendable_fastapi,fastapi_auth_jwt \
  --test-tags=/fastapi,/extendable,/extendable_fastapi,/fastapi_auth_jwt --stop-after-init
```
