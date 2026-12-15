/* Synthetic input for a text scan, not a buildable board application. */
void log_frame(void)
{
    HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_3);
    HAL_SPI_Transmit_DMA(&spi, frame, sizeof frame);
    HAL_IWDG_Refresh(&watchdog);
}
