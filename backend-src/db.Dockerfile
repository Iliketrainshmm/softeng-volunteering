FROM postgres:17-alpine

COPY sql/schema.sql /docker-entrypoint-initdb.d/schema.sql
