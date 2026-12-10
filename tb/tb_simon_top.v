`timescale 1ns / 1ps

module tb_simon_top;

    reg clk = 0;
    reg rst = 0;
    reg btn_u = 0, btn_d = 0, btn_l = 0, btn_r = 0;
    reg sw_mode = 0;
    wire [3:0] led;
    wire led_mode;
    wire tx;

    simon_top uut (.clk(clk), .rst(rst), .btn_u(btn_u), .btn_d(btn_d),
                   .btn_l(btn_l), .btn_r(btn_r), .sw_mode(sw_mode),
                   .led(led), .led_mode(led_mode), .tx(tx));

    always #5 clk = ~clk;

    reg skip_input = 0;

    always @(negedge clk) begin
        if (uut.state == 3 && uut.timer > 10 && uut.timer < uut.on_limit - 300000) uut.timer = uut.on_limit - 300000;
        if (uut.state == 4 && uut.timer > 10 && uut.timer < uut.off_limit - 300000) uut.timer = uut.off_limit - 300000;
        if (uut.state == 5 && skip_input && uut.timer > 10 && uut.timer < uut.in_limit - 1000) uut.timer = uut.in_limit - 1000;
        if ((uut.state == 6 || uut.state == 7) && uut.timer > 10 && uut.timer < 9700000) uut.timer = 9700000;
        if (uut.state == 6 && uut.timer > 10000010 && uut.timer < 109700000) uut.timer = 109700000;
        if (uut.state == 7 && uut.timer > 10000010 && uut.timer < 149700000) uut.timer = 149700000;
        if (uut.d1.cnt > 2 && uut.d1.cnt < 999000) uut.d1.cnt = 999000;
        if (uut.d2.cnt > 2 && uut.d2.cnt < 999000) uut.d2.cnt = 999000;
        if (uut.d3.cnt > 2 && uut.d3.cnt < 999000) uut.d3.cnt = 999000;
        if (uut.d4.cnt > 2 && uut.d4.cnt < 999000) uut.d4.cnt = 999000;
    end

    reg [7:0] rx;
    reg [7:0] got [0:255];
    integer n = 0;
    integer i;

    initial begin
        forever begin
            @(negedge tx);
            #52080;
            for (i = 0; i < 8; i = i + 1) begin
                #104160;
                rx[i] = tx;
            end
            #104160;
            got[n] = rx;
            n = n + 1;
            $display("FPGA sent %c", rx);
        end
    end

    function [7:0] letter(input [1:0] m);
        case (m)
            0: letter = "U";
            1: letter = "D";
            2: letter = "L";
            default: letter = "R";
        endcase
    endfunction

    task press(input [1:0] b);
        begin
            wait (uut.tx_busy == 0);
            if (b == 0) btn_u = 1;
            if (b == 1) btn_d = 1;
            if (b == 2) btn_l = 1;
            if (b == 3) btn_r = 1;
            #20000;
            btn_u = 0; btn_d = 0; btn_l = 0; btn_r = 0;
            #20000;
        end
    endtask

    integer lvl, k, start_n, ok;
    reg [1:0] wrong;

    task wait_for_turn;
        begin
            wait (uut.state == 5);
            wait (n > start_n && got[n - 1] == "I");
        end
    endtask

    task play_round(input integer level, input reverse);
        begin
            wait_for_turn;
            ok = (n == start_n + level + 1) && (got[n - 1] == "I");
            for (k = 0; k < level; k = k + 1)
                if (got[start_n + k] != letter(uut.seq[k])) ok = 0;
            if (ok) $display("Passed: level %0d sequence was sent, then I", level);
            else $display("Failed: level %0d sequence or I did not match", level);

            start_n = n;
            for (k = 0; k < level; k = k + 1) begin
                if (reverse) press(uut.seq[level - 1 - k]);
                else press(uut.seq[k]);
            end

            wait (n == start_n + level + 1);
            if (got[n - 1] == "W") $display("Passed: level %0d won, FPGA sent W", level);
            else $display("Failed: level %0d, no W after correct input", level);
            start_n = n;
        end
    endtask

    task start_game(input mode);
        begin
            wait (uut.state == 0);
            sw_mode = mode;
            #1000;
            start_n = n;
            press(0);
            wait (n == start_n + 1);
            if (got[n - 1] == (mode ? "V" : "C")) $display("Passed: game started, FPGA sent %c", got[n - 1]);
            else $display("Failed: expected %c at game start", mode ? "V" : "C");
            start_n = n;
        end
    endtask

    initial begin
        #900000000;
        $display("Failed: simulation timed out");
        $finish;
    end

    initial begin
        rst = 1;
        #100;
        rst = 0;
        if (uut.state == 0 && led == 4'b1111) $display("Passed: reset puts the game in idle with all LEDs on");
        else $display("Failed: reset did not go to idle");

        start_game(0);
        for (lvl = 1; lvl <= 3; lvl = lvl + 1)
            play_round(lvl, 0);

        wait_for_turn;
        start_n = n;
        wrong = uut.seq[0] + 1;
        press(wrong);
        wait (n == start_n + 2);
        wait (uut.state == 0);
        if (got[n - 1] == "X" && uut.lvl == 0 && led == 4'b1111) $display("Passed: wrong button sent X and went back to idle");
        else $display("Failed: wrong button did not end the game");

        start_game(1);
        if (led_mode == 1) $display("Passed: LD4 is on in reverse mode");
        else $display("Failed: LD4 is off in reverse mode");
        sw_mode = 0;
        for (lvl = 1; lvl <= 3; lvl = lvl + 1)
            play_round(lvl, 1);
        if (led_mode == 1) $display("Passed: flipping SW0 mid-game does not change the mode");
        else $display("Failed: mode changed when SW0 was flipped mid-game");

        wait_for_turn;
        start_n = n;
        skip_input = 1;
        wait (n == start_n + 1);
        skip_input = 0;
        wait (uut.state == 0);
        if (got[n - 1] == "T") $display("Passed: waiting too long sent T and went back to idle");
        else $display("Failed: timeout did not send T");

        start_game(0);
        wait (uut.state == 3);
        #1000;
        rst = 1;
        #100;
        rst = 0;
        if (uut.state == 0 && uut.lvl == 0) $display("Passed: reset during a game goes back to idle");
        else $display("Failed: reset during a game did not work");

        $display("Simon game test finished");
        $finish;
    end

endmodule
