resource "google_cloud_run_v2_service" "app" {
  name     = var.service
  location = var.region

  # LB（サーバーレス NEG）経由のアクセスだけ受ける。platform の drift 検査がこの値を見ている
  ingress = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"

  # サービスを消すときは、先に false にして apply してから destroy する
  deletion_protection = true

  template {
    # platform が作った実行アカウント。既定の compute SA では動かさない
    service_account = "run-${var.service}@${var.project_id}.iam.gserviceaccount.com"

    # Streamlit はブラウザと WebSocket をつなぎっぱなしにする。1 本を最長 1 時間まで保つ
    # （切れたらブラウザがつなぎ直す）。タブを開いている間は、その分の料金がかかる
    timeout = "3600s"

    scaling {
      min_instance_count = 0
      # アップロードした画像はインスタンスのメモリにある。2 台目に振られると見えなくなるので 1 台
      max_instance_count = 1
    }

    containers {
      image = var.image

      ports {
        container_port = 8080
      }

      resources {
        limits = {
          cpu = "1"
          # アップロードした画像と GIF のコマをメモリに持つ。コマは app.py の上限で 430MB ほどまで
          memory = "2Gi"
        }
      }
    }
  }
}

output "cloud_run_uri" {
  description = "Cloud Run の URL。ingress を絞っているので、外からは platform の LB（https://<キー>.takachanman.com）経由で開く"
  value       = google_cloud_run_v2_service.app.uri
}
