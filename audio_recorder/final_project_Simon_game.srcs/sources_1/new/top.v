`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 11/19/2026 06:36:27 PM
// Design Name: 
// Module Name: top
// Project Name: 
// Target Devices: 
// Tool Versions: 
// Description: 
// 
// Dependencies: 
// 
// Revision:
// Revision 0.01 - File Created
// Additional Comments:
// 
//////////////////////////////////////////////////////////////////////////////////

module audio_top(
    input wire CLK100MHZ,
    input wire BTNU,
    output wire M_CLK,
    input wire M_DATA,
    output wire M_LRSEL,
    output wire UART_RXD_OUT,
    output wire LED
);
    assign M_LRSEL = 1'b0; // Sample on rising edge
    assign LED = BTNU;     // Light LED0 while recording

    wire [7:0] pcm_sample;
    wire sample_ready;

    pdm_to_pcm mic_inst (
        .clk(CLK100MHZ),
        .enable(BTNU),
        .m_clk(M_CLK),
        .m_data(M_DATA),
        .pcm_out(pcm_sample),
        .sample_valid(sample_ready)
    );

    uart_tx uart_inst (
        .clk(CLK100MHZ),
        .tx_start(sample_ready),
        .data_in(pcm_sample),
        .tx(UART_RXD_OUT)
    );
endmodule

