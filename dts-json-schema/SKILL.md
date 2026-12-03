---
name: dts-json-schema
description: Describe JSON data structures as readable TypeScript .d.ts files, generate JSON Schema from them with ts-json-schema-generator, and validate JSON files against the generated schema. The .d.ts file is the source of truth that developers read; the JSON Schema is a generated artifact. Invoked explicitly only.
disable-model-invocation: true
---

# JSON Schema from TypeScript .d.ts

The `.d.ts` file is the schema that people read and edit. The JSON Schema is generated from it and is never edited by hand. Write the `.d.ts` so that a developer who opens it understands the data without reading the generated JSON.

## Where files go

Unless the request names another place, or the project already keeps schemas somewhere, use:

```
schemas/
├── common.d.ts               # types shared by several schemas
├── order.d.ts                # one schema, root type Order
└── generated/
    └── order.schema.json     # generated, do not edit
```

One `.d.ts` file describes one schema with one root type. Name the file after the root type in kebab-case: `order-item.d.ts` holds `OrderItem`. The script relies on this to find the root.

## How to write the .d.ts

Before writing, find out what the data is from the project: the code that reads or writes it, example payloads, the API or config it belongs to. The header and the comments depend on this.

**Header.** Start the file with a `/** ... */` comment of two to four lines: what the data is, who produces and consumes it, and where it is used (an endpoint, a config file, a message queue). The script copies it into the schema's `description`.

**Split by meaning.** Each interface describes one concept. When a group of fields forms a thing of its own (an address, a price with its currency, an author), give it its own interface, even if it is used once. Do not write inline object types inside other types except for trivial pairs; a named type reads better and gets its own entry in the schema. Avoid one huge interface with dozens of fields.

**Order: from general to specific.** Header, then imports, then the root type, then the types it uses in the order they first appear. Keep an enum or a small helper type right after the interface that uses it. Types used by several schemas go to `common.d.ts` and are imported, not copied.

**Export every type.** The generator finds types by name, and exported types become named `definitions` in the schema.

**Comments only where the name is not enough.** Explain units, meaning, the reference point of a value, or a non-obvious rule. Do not restate the field name.

```ts
/** User name */             // useless: repeats the name
name: string;

/** Price in minor units (cents), without VAT. */
amount: number;               // useful: the name alone would mislead
```

Write comments in the language the project's documentation uses.

**Field names match the JSON exactly.** The file describes data on the wire, not TypeScript code style: if the JSON uses `created_at`, the field is `created_at`.

**Constraints go in JSDoc tags, not in prose.** The generator turns them into checks:

| Need | Write |
| --- | --- |
| Integer | `/** @asType integer */` before a `number` field or a `type Id = number` |
| Range, length | `@minimum 0`, `@maximum 100`, `@minLength 1`, `@maxLength 64`, `@minItems 1` |
| Pattern | `@pattern ^[A-Z]{3}-\d+$` |
| Format | `@format email`, `date-time`, `date`, `uri`, `uuid` |
| Default, example | `@default "draft"`, `@examples ["ABC-1"]` |
| Open object | `[key: string]: unknown;` as the last member of the interface |

Without `@asType integer`, a `number` field accepts `1.5`. Objects are closed by default: an unknown field fails validation. Open an object only when the data really carries extra fields; the `@additionalProperties` tag does not work on interfaces.

**Enumerations.** For a plain set of strings use a union: `type Status = "draft" | "paid"`. Use `enum` when the values need names, and give every member an explicit string value; a numeric enum without values becomes `0, 1, 2` in the schema. Comments on individual enum members do not reach the schema, so put needed explanations on the enum itself.

**Optional and null are different.** `note?: string` means the field may be absent. `note: string | null` means it is always present but may be empty. Use both only when the data really allows both.

**Maps and dates.** A map with arbitrary keys is `Record<string, T>`. A date is `string` with `@format date-time` (or `date`), not `Date`.

**Stay within plain types.** Interfaces, type aliases, unions, literal types, arrays, `Record`, imports. Avoid functions, classes, conditional and mapped types, and deep generics: the generator either rejects them or produces a schema nobody can read.

### Example

```ts
/**
 * Order created by the storefront checkout.
 * Sent to POST /api/orders and stored as-is in the orders table.
 */
import { Money } from "./common";

export interface Order {
  /** @asType integer @minimum 1 */
  id: number;
  status: OrderStatus;
  customer: Customer;
  /** @minItems 1 */
  items: OrderItem[];
  /** @format date-time */
  created_at: string;
  /** Free text from the customer, shown to the courier. */
  note?: string;
}

export type OrderStatus = "draft" | "paid" | "shipped" | "cancelled";

export interface Customer {
  name: string;
  /** @format email */
  email: string;
}

export interface OrderItem {
  /** @pattern ^[A-Z]{3}-\d+$ */
  sku: string;
  /** @asType integer @minimum 1 */
  quantity: number;
  /** Price of one unit at the moment of purchase. */
  unit_price: Money;
}
```

## Generate and validate

The script runs the tools through `npx`, so nothing is added to the project. It needs Node.js with npm; the first run downloads the packages and takes a little longer.

```bash
node <skill-dir>/scripts/dts-schema.mjs generate schemas/order.d.ts [more.d.ts ...]
node <skill-dir>/scripts/dts-schema.mjs validate schemas/generated/order.schema.json data.json [more.json ...]
```

`generate` writes `<dir of the file>/generated/<name>.schema.json` by default; `--out-dir DIR` changes the folder, `--type Name` overrides the root type for a single file. It adds a `$comment` that the file is generated and copies the header into `description`. Output is JSON Schema draft-07. Run it only on schema files, not on `common.d.ts`, which has no root.

`validate` uses ajv with format checks and prints every error with its path, such as `data/items/0/sku must match pattern ...`. Exit code 0 means all files are valid.

After changing a `.d.ts`, regenerate its schema and every schema whose file imports it. When the schema has real examples nearby (fixtures, sample payloads), validate them: it is the fastest check that the `.d.ts` matches the data.

When generation fails, the message names the file, line and column. `No root type "X" found` means the file name and the root type name do not match.
