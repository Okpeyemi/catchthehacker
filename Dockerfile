FROM nginx:alpine

# Copie ton image dans le répertoire de Nginx
COPY rectangle.png /usr/share/nginx/html/

# Optionnel : Copie le fichier index.html si tu en as un
COPY index.html /usr/share/nginx/html/

# Expose le port 80
EXPOSE 80

# Nginx démarre automatiquement avec l'image de base
CMD ["nginx", "-g", "daemon off;"]