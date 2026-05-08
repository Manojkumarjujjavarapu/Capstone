# ============================================================
# ShopNex AI Frontend - Production Docker Image
# Multi-stage: Build with Node, serve with Nginx
# ============================================================

# ---- Build Stage ----
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package files and install deps
COPY package.json package-lock.json* ./
RUN npm ci

# Copy source and build
COPY . .
RUN npm run build

# ---- Production Stage ----
FROM nginx:alpine

# Copy nginx config as a TEMPLATE (envsubst auto-processes at startup)
# nginx:alpine auto-runs envsubst on files in /etc/nginx/templates/
# and outputs them to /etc/nginx/conf.d/ stripping the .template suffix
COPY nginx.conf /etc/nginx/templates/default.conf.template

# Copy built assets from builder
COPY --from=builder /app/dist /usr/share/nginx/html

# Expose port 80
EXPOSE 80

# Set default BACKEND_URL (overridden by Azure Container Apps env var)
ENV BACKEND_URL=http://localhost:8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:80/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
