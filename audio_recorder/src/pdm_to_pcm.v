`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 11/19/2026 06:42:25 PM
// Design Name: 
// Module Name: pdm_to_pcm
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


module pdm_to_pcm(
    input wire clk,             // 100 MHz
    input wire enable,          // High while recording (BTNU)
    output reg m_clk = 0,       // ~2 MHz mic clock
    input wire m_data,          // 1-bit PDM data from mic
    output reg [7:0] pcm_out,   // 8-bit unsigned PCM sample
    output reg sample_valid = 0 // Pulses high for 1 cycle when sample is ready
);
    // Divide 100 MHz by 50 -> 2 MHz M_CLK (toggle every 25 cycles)
    reg [4:0] clk_cnt = 0;
    reg [6:0] bit_cnt = 0;
    reg [7:0] ones_acc = 0;

    always @(posedge clk) begin
        sample_valid <= 1'b0;
        
        if (!enable) begin
            clk_cnt <= 0;
            m_clk <= 0;
            bit_cnt <= 0;
            ones_acc <= 0;
        end else begin
            if (clk_cnt == 24) begin
                clk_cnt <= 0;
                m_clk <= ~m_clk;
                
                // Sample M_DATA right before rising edge (when m_clk transitions 0 -> 1)
                if (m_clk == 1'b0) begin
                    if (bit_cnt == 127) begin
                        // Multiply by 2 to use full 0-255 8-bit dynamic range
                        pcm_out <= (ones_acc + m_data) << 1;
                        sample_valid <= 1'b1;
                        bit_cnt <= 0;
                        ones_acc <= 0;
                    end else begin
                        ones_acc <= ones_acc + m_data;
                        bit_cnt <= bit_cnt + 1;
                    end
                end
            end else begin
                clk_cnt <= clk_cnt + 1;
            end
        end
    end
endmodule
