`timescale 1ns / 1ps

module tb_simon_top;

    reg clk = 0;
    reg rst = 0;
    reg btn_u = 0, btn_d = 0, btn_l = 0, btn_r = 0;
    wire [3:0] led;
    wire tx;

    simon_top uut (.clk(clk), .rst(rst), .btn_u(btn_u), .btn_d(btn_d),
                   .btn_l(btn_l), .btn_r(btn_r), .led(led), .tx(tx));

    always #5 clk = ~clk;

    always @(negedge clk) begin
        if (uut.state == 2 && uut.timer > 10 && uut.timer < 99700000) uut.timer = 99700000;
        if (uut.state == 3 && uut.timer > 10 && uut.timer < 49700000) uut.timer = 49700000;
        if ((uut.state == 5 || uut.state == 6) && uut.timer > 10 && uut.timer < 9700000) uut.timer = 9700000;
        if (uut.state == 5 && uut.timer > 10000010 && uut.timer < 119700000) uut.timer = 119700000;
        if (uut.state == 6 && uut.timer > 10000010 && uut.timer < 149700000) uut.timer = 149700000;
        if (uut.d1.cnt > 2 && uut.d1.cnt < 999000) uut.d1.cnt = 999000;
        if (uut.d2.cnt > 2 && uut.d2.cnt < 999000) uut.d2.cnt = 999000;
        if (uut.d3.cnt > 2 && uut.d3.cnt < 999000) uut.d3.cnt = 999000;
        if (uut.d4.cnt > 2 && uut.d4.cnt < 999000) uut.d4.cnt = 999000;
    end

    reg [7:0] rx;
    reg [7:0] got [0:63];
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

    initial begin
        #500000000;
        $display("Failed: simulation timed out");
        $finish;
    end

    initial begin
        rst = 1;
        #100;
        rst = 0;
        if (uut.state == 0 && led == 4'b1111) $display("Passed: reset puts the game in idle with all LEDs on");
        else $display("Failed: reset did not go to idle");

        press(0);
        start_n = n;

        for (lvl = 1; lvl <= 3; lvl = lvl + 1) begin
            wait (uut.state == 4);
            ok = (n == start_n + lvl);
            for (k = 0; k < lvl; k = k + 1)
                if (got[start_n + k] != letter(uut.seq[k])) ok = 0;
            if (ok) $display("Passed: level %0d sequence was sent correctly", lvl);
            else $display("Failed: level %0d sequence did not match", lvl);

            for (k = 0; k < lvl; k = k + 1)
                press(uut.seq[k]);

            wait (n == start_n + 2 * lvl + 1);
            if (got[n - 1] == "W") $display("Passed: level %0d won, FPGA sent W", lvl);
            else $display("Failed: level %0d, no W after correct input", lvl);
            start_n = n;
        end

        wait (uut.state == 4);
        start_n = n;
        wrong = uut.seq[0] + 1;
        press(wrong);
        wait (n == start_n + 2);
        wait (uut.state == 0);
        if (got[n - 1] == "X" && uut.lvl == 0 && led == 4'b1111) $display("Passed: wrong button sent X and went back to idle");
        else $display("Failed: wrong button did not end the game");

        press(1);
        wait (uut.state == 2);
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
