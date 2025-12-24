FROM node:18-alpine
WORKDIR /app
COPY frontend/package.json ./
RUN npm install --legacy-peer-deps --no-audit --no-fund || npm install --force --no-audit --no-fund
COPY frontend .
RUN npm run build
EXPOSE 3000
ENV PORT=3000
CMD ["npm","run","start"]