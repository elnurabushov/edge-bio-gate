# Ən yüngül və sürətli Node.js versiyası
FROM node:20-alpine

# İş qovluğumuzu təyin edirik
WORKDIR /app

# Paket siyahısını kopyalayıb yükləyirik
COPY package*.json ./
RUN npm install

# Bütün kodları kopyalayırıq
COPY . .

# Veb səhifəni "Production" (Canlı) rejimə yığırıq
RUN npm run build

# Qapını xarici şəbəkəyə tam açırıq!
ENV HOST=0.0.0.0
ENV PORT=3000

# Sistemi başladırıq
CMD ["npm", "run", "start"]
