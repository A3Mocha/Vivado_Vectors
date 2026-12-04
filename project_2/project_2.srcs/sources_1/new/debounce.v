module debounce(
    input clk,
    input btn,
    output reg pulse
);
    reg [19:0] cnt = 0;
    reg state = 0;
    reg prev = 0;

    always @(posedge clk) begin
        if (btn == state) begin
            cnt <= 0;
        end else begin
            cnt <= cnt + 1;
            if (cnt == 20'd1000000) begin
                state <= btn;
                cnt <= 0;
            end
        end
        prev <= state;
        pulse <= state & ~prev;
    end
endmodule