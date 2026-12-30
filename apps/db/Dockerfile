# Banco dos três ambientes: a mesma base Alpine de antes, mais a busca por significado (pgvector 0.8.7, licença PostgreSQL).
FROM postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67 AS obra
RUN apk add --no-cache build-base
# O código-fonte é conferido pelo resumo antes de compilar.
RUN mkdir /obra && cd /obra && wget -q -O v.tar.gz https://github.com/pgvector/pgvector/archive/refs/tags/v0.8.7.tar.gz \
    && echo 'cac0b10c360f05b2d521200105ba3697e773d4cd3731f5a915a7e37ebe0bea85  v.tar.gz' | sha256sum -c -
# Sem instrução própria do processador que constrói: a imagem serve em outra máquina da mesma arquitetura.
RUN cd /obra && tar xzf v.tar.gz && cd pgvector-0.8.7 && make -s OPTFLAGS="" with_llvm=no && make -s with_llvm=no install DESTDIR=/pronto \
    && d="/pronto$(pg_config --sharedir)/extension" && echo 'trusted = true' >> "$d/vector.control" && cp LICENSE "$d/vector.LICENSE" && rm -rf /pronto/usr/local/include
FROM postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67
# Confiável: o dono do banco liga a extensão na migração, sem usar o superusuário.
COPY --from=obra /pronto/ /
