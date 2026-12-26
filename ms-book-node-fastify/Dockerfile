FROM node:26-trixie-slim

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY server.js ./
COPY src ./src

ENV NODE_ENV=production
EXPOSE 8080
CMD ["node", "server.js"]
