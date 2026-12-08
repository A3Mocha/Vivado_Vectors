module uart_tx(
    input clk,
    input start,
    input [7:0] data,
    output reg tx = 1,
    output reg busy = 0
);
    parameter CLKS_PER_BIT = 10416;
    reg [13:0] cnt = 0;
    reg [3:0] bit_idx = 0;
    reg [9:0] shift = 10'b1111111111;

    always @(posedge clk) begin
        if (!busy) begin
            tx <= 1;
            if (start) begin
                shift <= {1'b1, data, 1'b0};
                busy <= 1;
                cnt <= 0;
                bit_idx <= 0;
            end
        end else begin
            tx <= shift[bit_idx];
            if (cnt < CLKS_PER_BIT - 1) begin
                cnt <= cnt + 1;
            end else begin
                cnt <= 0;
                if (bit_idx == 9)
                    busy <= 0;
                else
                    bit_idx <= bit_idx + 1;
            end
        end
    end
endmodule