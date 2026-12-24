FROM python:3.12-slim

WORKDIR /app

# Installed before the code is copied, so that a change in the code
# does not install the packages again.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# The app runs as an ordinary user, not as root.
RUN useradd --create-home lims && mkdir /data && chown lims /data
USER lims

ENV LIMS_DATA=/data PYTHONUNBUFFERED=1
VOLUME /data
EXPOSE 8000

CMD ["waitress-serve", "--listen=0.0.0.0:8000", "--call", "app:create_app"]
