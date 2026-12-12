FROM node:20-slim

WORKDIR /app

COPY --chown=node:node package*.json ./
RUN chown node:node /app && npm install && chown -R node:node /app

COPY --chown=node:node . .
USER node
RUN npx nuxt prepare

# El proxy /api -> backend se fija al compilar (routeRules)
ARG NUXT_BACKEND_URL=http://localhost:8000
ENV NUXT_BACKEND_URL=$NUXT_BACKEND_URL
RUN npm run build

EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD node -e "fetch('http://127.0.0.1:3000/').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"

CMD ["node", ".output/server/index.mjs"]
