`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 11/19/2026 06:43:11 PM
// Design Name: 
// Module Name: uart_tx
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


module uart_tx(
    input wire clk,          // 100 MHz
    input wire tx_start,     // Pulse high to send data_in
    input wire [7:0] data_in,
    output reg tx = 1'b1     // Idle high
);
    // 100 MHz / 1,000,000 baud = 100 clock cycles per bit
    localparam CLKS_PER_BIT = 100;
    
    reg [3:0] bit_idx = 0;
    reg [6:0] clk_cnt = 0;
    reg [9:0] shift_reg = 10'b1111111111;
    reg busy = 0;

    always @(posedge clk) begin
        if (!busy) begin
            tx <= 1'b1;
            if (tx_start) begin
                // Frame: {Stop bit (1), 8 data bits, Start bit (0)}
                shift_reg <= {1'b1, data_in, 1'b0};
                busy <= 1'b1;
                clk_cnt <= 0;
                bit_idx <= 0;
            end
        end else begin
            tx <= shift_reg[0];
            if (clk_cnt == CLKS_PER_BIT - 1) begin
                clk_cnt <= 0;
                shift_reg <= {1'b1, shift_reg[9:1]};
                if (bit_idx == 9)
                    busy <= 1'b0;
                else
                    bit_idx <= bit_idx + 1;
            end else begin
                clk_cnt <= clk_cnt + 1;
            end
        end
    end
endmodule

