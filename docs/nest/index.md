# NestJS

**NestJS** is a framework for building backend APIs with **Node.js** and **TypeScript**. It gives your code a clear structure: modules, controllers, services, dependency injection, validation, guards, testing and more, all built in. Teams use it to build APIs that stay easy to change as they grow.

In this course you'll learn:

- TypeScript and the NestJS building blocks: **controllers**, **providers** (services) and **modules**
- Validating input with DTOs, and the request pipeline: **pipes, guards, interceptors and exception filters**
- Saving data in a real database with **TypeORM**
- Configuration and **testing** (unit tests and end-to-end tests with Vitest)
- **JWT authentication** and roles, **OpenAPI/Swagger** docs, versioning and rate limiting
- Events, scheduled jobs and **WebSockets**
- A complete project: a **Bookmarks API** with auth, a database, tests and a Dockerfile

The course uses **NestJS 12** with the modern defaults: ES modules, TypeScript 6 and Vitest. Every code example on these pages is type-checked, and every project is tested automatically.

## Requirements

- Basic JavaScript: variables, functions, objects, arrays, `async`/`await`. You'll learn the TypeScript you need in the first lesson.
- The [HTTP & REST API Design](/api/) course. You should know what a request, a status code and JSON are.
- [SQL](/sql/) basics help in the database lesson.
- **Node.js 24 LTS** (NestJS 12 needs at least Node.js 22.12).

## Course outline

### 🌱 Beginner

1. [Introduction & Setup](./beginner/01-introduction)
2. [Controllers & Routing](./beginner/02-controllers)
3. [Providers & Dependency Injection](./beginner/03-providers)
4. [Modules](./beginner/04-modules)

### 🌿 Intermediate

1. [Validation & DTOs](./intermediate/01-validation)
2. [Pipes, Guards, Interceptors & Filters](./intermediate/02-request-pipeline)
3. [Databases with TypeORM](./intermediate/03-typeorm)
4. [Configuration & Testing](./intermediate/04-config-and-testing)

### 🌳 Advanced

1. [Authentication with JWT](./advanced/01-authentication)
2. [OpenAPI, Versioning & Rate Limiting](./advanced/02-openapi-and-production)
3. [Events, Scheduling & WebSockets](./advanced/03-events-scheduling-websockets)
4. [Project: Bookmarks API](./advanced/04-project-bookmarks-api)

👉 [Start the first lesson](./beginner/01-introduction)
