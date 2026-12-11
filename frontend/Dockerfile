FROM node:20-slim

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npx nuxt prepare

# El proxy /api -> backend se fija al compilar (routeRules)
ARG NUXT_BACKEND_URL=http://localhost:8000
ENV NUXT_BACKEND_URL=$NUXT_BACKEND_URL
RUN npm run build

EXPOSE 3000

CMD ["node", ".output/server/index.mjs"]
