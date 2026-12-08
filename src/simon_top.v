module simon_top(
    input clk,
    input rst,
    input btn_u,
    input btn_d,
    input btn_l,
    input btn_r,
    input sw_mode,          // SW0: 0 = Classic, 1 = Reverse Mode
    output reg [3:0] led,
    output led_mode,        // LD4: lights up when Reverse Mode is selected
    output tx
);
    wire p_u, p_d, p_l, p_r;
    debounce d1(clk, btn_u, p_u);
    debounce d2(clk, btn_d, p_d);
    debounce d3(clk, btn_l, p_l);
    debounce d4(clk, btn_r, p_r);

    reg tx_start = 0;
    reg [7:0] tx_data = 0;
    wire tx_busy;
    uart_tx u1(clk, tx_start, tx_data, tx, tx_busy);

    reg [15:0] lfsr = 16'hACE1;
    reg [1:0] seq [0:15];
    reg [4:0] lvl = 0;
    reg [4:0] idx = 0;
    reg [29:0] timer = 0;

    reg mode_rev = 0;
    reg timeout_lose = 0;
    assign led_mode = (state == S_IDLE) ? sw_mode : mode_rev;

    // Progressive timing limits (100 MHz clock)
    wire [4:0] lvl_idx = (lvl > 5'd0) ? (lvl - 5'd1) : 5'd0;
    wire [29:0] on_limit  = (lvl_idx >= 5'd10) ? 30'd30000000  : (30'd100000000 - lvl_idx * 30'd7000000);
    wire [29:0] off_limit = (lvl_idx >= 5'd11) ? 30'd15000000  : (30'd50000000  - lvl_idx * 30'd3000000);
    wire [29:0] in_limit  = (lvl_idx >= 5'd12) ? 30'd200000000 : (30'd500000000 - lvl_idx * 30'd25000000);

    // Expected button: forward in Classic, backwards in Reverse
    wire [1:0] expected = mode_rev ? seq[lvl - 5'd1 - idx] : seq[idx];

    localparam S_IDLE = 0, S_MODE_TX = 1, S_ADD = 2, S_SHOW_ON = 3,
               S_SHOW_OFF = 4, S_INPUT = 5, S_WIN = 6, S_LOSE = 7;
    reg [2:0] state = S_IDLE;

    reg [1:0] pressed;

    always @(posedge clk) begin
        lfsr <= {lfsr[14:0], lfsr[15] ^ lfsr[13] ^ lfsr[12] ^ lfsr[10]};
        tx_start <= 0;

        if (rst) begin
            state <= S_IDLE;
            lvl <= 0;
            idx <= 0;
            timer <= 0;
            timeout_lose <= 0;
            led <= 4'b1111;
        end else begin
            case (state)
                S_IDLE: begin
                    led <= 4'b1111;
                    if (p_u || p_d || p_l || p_r) begin
                        mode_rev <= sw_mode;
                        lvl <= 0;
                        timer <= 0;
                        timeout_lose <= 0;
                        state <= S_MODE_TX;
                    end
                end

                // Send 'C' (Classic) or 'V' (Reverse) and wait 2ms before first color
                S_MODE_TX: begin
                    led <= 4'b0000;
                    if (timer == 0) begin
                        tx_data <= mode_rev ? "V" : "C";
                        tx_start <= 1;
                    end
                    if (timer >= 30'd200000) begin
                        timer <= 0;
                        state <= S_ADD;
                    end else begin
                        timer <= timer + 1;
                    end
                end

                S_ADD: begin
                    seq[lvl] <= lfsr[1:0];
                    lvl <= lvl + 1;
                    idx <= 0;
                    timer <= 0;
                    state <= S_SHOW_ON;
                end

                S_SHOW_ON: begin
                    if (timer == 0) begin
                        case (seq[idx])
                            2'd0: begin led <= 4'b0001; tx_data <= "U"; end
                            2'd1: begin led <= 4'b0010; tx_data <= "D"; end
                            2'd2: begin led <= 4'b0100; tx_data <= "L"; end
                            2'd3: begin led <= 4'b1000; tx_data <= "R"; end
                        endcase
                        tx_start <= 1;
                    end
                    if (timer >= on_limit) begin
                        timer <= 0;
                        state <= S_SHOW_OFF;
                    end else begin
                        timer <= timer + 1;
                    end
                end

                S_SHOW_OFF: begin
                    led <= 4'b0000;
                    if (timer >= off_limit) begin
                        timer <= 0;
                        if (idx + 1 < lvl) begin
                            idx <= idx + 1;
                            state <= S_SHOW_ON;
                        end else begin
                            idx <= 0;
                            tx_data <= "I"; // Tell Python to start input countdown bar
                            tx_start <= 1;
                            state <= S_INPUT;
                        end
                    end else begin
                        timer <= timer + 1;
                    end
                end

                S_INPUT: begin
                    led <= {btn_r, btn_l, btn_d, btn_u};
                    if (timer >= in_limit) begin
                        timeout_lose <= 1;
                        timer <= 0;
                        state <= S_LOSE;
                    end else if (p_u || p_d || p_l || p_r) begin
                        if (p_u) begin pressed = 2'd0; tx_data <= "U"; end
                        else if (p_d) begin pressed = 2'd1; tx_data <= "D"; end
                        else if (p_l) begin pressed = 2'd2; tx_data <= "L"; end
                        else begin pressed = 2'd3; tx_data <= "R"; end
                        tx_start <= 1;

                        if (pressed == expected) begin
                            timer <= 0; // Reset per-input countdown for next press
                            if (idx + 1 == lvl) begin
                                state <= S_WIN;
                            end else begin
                                idx <= idx + 1;
                            end
                        end else begin
                            timeout_lose <= 0;
                            timer <= 0;
                            state <= S_LOSE;
                        end
                    end else begin
                        timer <= timer + 1;
                    end
                end

                S_WIN: begin
                    led <= 4'b0000;
                    if (timer == 30'd10000000) begin
                        tx_data <= "W";
                        tx_start <= 1;
                    end
                    if (timer >= 30'd110000000) begin
                        timer <= 0;
                        if (lvl == 16)
                            state <= S_IDLE;
                        else
                            state <= S_ADD;
                    end else begin
                        timer <= timer + 1;
                    end
                end

                S_LOSE: begin
                    led <= 4'b1111;
                    if (timer == 30'd10000000) begin
                        tx_data <= timeout_lose ? "T" : "X";
                        tx_start <= 1;
                    end
                    if (timer >= 30'd150000000) begin
                        lvl <= 0;
                        timer <= 0;
                        timeout_lose <= 0;
                        state <= S_IDLE;
                    end else begin
                        timer <= timer + 1;
                    end
                end
            endcase
        end
    end
endmodule