# Build stage
FROM node:20-alpine AS builder

WORKDIR /app

# Install dependencies (including lock file)
COPY package*.json ./
RUN npm ci --prefer-offline

# Copy source files
COPY . .

# Build the application
RUN npm run build

# Production stage
FROM node:20-alpine AS runner

WORKDIR /app

# Copy built files
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/package*.json ./

# Install production dependencies
RUN npm install -g serve && npm install --production --prefer-offline

# Expose port
EXPOSE 3000

# Start server
CMD ["serve", "-s", ".next", "-l", "3000"]
