#include <stdio.h>
#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "nvs_flash.h"
#include "esp_wifi.h"
#include "esp_event.h"
#include "esp_log.h"
#include "esp_system.h"
#include "driver/uart.h"

#define WIFI_CHANNEL 6
#define UART_PORT UART_NUM_0
#define UART_TXD_PIN 1
#define UART_RXD_PIN 3
#define UART_BAUD_RATE 921600

static const char *TAG = "CSI_RECEIVER";

// Wi-Fi CSI Rx callback function
static void wifi_csi_rx_cb(void *ctx, wifi_csi_info_t *info) {
    if (!info || !info->buf || info->len == 0) {
        return;
    }

    // Packet sequence counter
    static uint32_t seq_num = 0;
    seq_num++;

    // Structuring packet output
    // Magic: 0xAA, 0xBB (2 bytes)
    // Sequence: 4 bytes
    // RSSI: 1 byte
    // Noise floor: 1 byte
    // CSI Length: 2 bytes
    // Payload: CSI Length bytes (alternating I/Q)
    // Footer: 0xCC, 0xDD (2 bytes)

    uint8_t magic[2] = {0xAA, 0xBB};
    uint8_t rssi = info->rx_ctrl.rssi;
    uint8_t noise_floor = info->rx_ctrl.noise_floor;
    uint16_t csi_len = info->len;
    uint8_t footer[2] = {0xCC, 0xDD};

    // Fast output to UART
    uart_write_bytes(UART_PORT, (const char *)magic, 2);
    uart_write_bytes(UART_PORT, (const char *)&seq_num, 4);
    uart_write_bytes(UART_PORT, (const char *)&rssi, 1);
    uart_write_bytes(UART_PORT, (const char *)&noise_floor, 1);
    uart_write_bytes(UART_PORT, (const char *)&csi_len, 2);
    uart_write_bytes(UART_PORT, (const char *)info->buf, csi_len);
    uart_write_bytes(UART_PORT, (const char *)footer, 2);
}

// Initialise UART for high-speed streaming
static void init_uart(void) {
    const uart_config_t uart_config = {
        .baud_rate = UART_BAUD_RATE,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };
    
    // Configure console UART (port 0) with new settings
    ESP_ERROR_CHECK(uart_driver_install(UART_PORT, 2048, 0, 0, NULL, 0));
    ESP_ERROR_CHECK(uart_param_config(UART_PORT, &uart_config));
}

// Initialise WiFi in Promiscuous Mode with CSI collection
static void init_wifi(void) {
    ESP_ERROR_CHECK(esp_netif_init());
    ESP_ERROR_CHECK(esp_event_loop_create_default());

    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&cfg));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_NULL));
    ESP_ERROR_CHECK(esp_wifi_start());

    // Channel State Information (CSI) config
    wifi_csi_config_t csi_config = {
        .enable = true,
        .filter_mask = WIFI_CSI_FILTER_MASK_ALL,
    };
    
    ESP_ERROR_CHECK(esp_wifi_set_csi_config(&csi_config));
    ESP_ERROR_CHECK(esp_wifi_set_csi_rx_cb(wifi_csi_rx_cb, NULL));
    ESP_ERROR_CHECK(esp_wifi_set_csi(true));

    // Promiscuous mode config to capture packets without AP connection
    ESP_ERROR_CHECK(esp_wifi_set_promiscuous(true));
    wifi_promiscuous_filter_t filter = {
        .filter_mask = WIFI_PROMIS_FILTER_MASK_ALL
    };
    ESP_ERROR_CHECK(esp_wifi_set_promiscuous_filter(&filter));
    ESP_ERROR_CHECK(esp_wifi_set_channel(WIFI_CHANNEL, WIFI_SECOND_CHAN_NONE));

    ESP_LOGI(TAG, "Wi-Fi promiscuous CSI capture initialized on channel %d.", WIFI_CHANNEL);
}

void app_main(void) {
    // Initialise flash
    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ret = nvs_flash_init();
    }
    ESP_ERROR_CHECK(ret);

    // Initialise High-speed UART
    init_uart();

    // Initialise Wi-Fi CSI Capture
    init_wifi();

    ESP_LOGI(TAG, "ESP32-S3 Smart Home Telemetry Firmware Started successfully.");
    
    // Main loop: keep task alive
    while (1) {
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
