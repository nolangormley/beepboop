// BEEPBOOP: UART0 on GP0/GP1 for the serial link to the Pi. 
#pragma once
#define UART_DRIVER SIOD0
#define UART_TX_PIN GP0
#define UART_RX_PIN GP1

// Without a USB host the RP2040 reports a suspended bus, and QMK then stops sending reports.
// Keep the keyboard running, so the reports still go out on the UART.
#define NO_USB_STARTUP_CHECK
