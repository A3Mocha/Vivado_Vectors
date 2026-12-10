`timescale 1ns / 1ps

module tb_uart_tx;

    reg clk = 0;
    reg start = 0;
    reg [7:0] data = 0;
    wire tx;
    wire busy;

    reg [7:0] rx;
    integer i;

    uart_tx uut (.clk(clk), .start(start), .data(data), .tx(tx), .busy(busy));

    always #5 clk = ~clk;

    task send_byte(input [7:0] b);
        begin
            @(negedge clk);
            data = b;
            start = 1;
            @(negedge clk);
            start = 0;

            @(negedge tx);
            #52080;
            for (i = 0; i < 8; i = i + 1) begin
                #104160;
                rx[i] = tx;
            end
            #104160;

            if (rx == b && tx == 1) $display("Passed: sent %c, received %c", b, rx);
            else $display("Failed: sent %c, received %c", b, rx);

            wait (busy == 0);
            #1000;
        end
    endtask

    initial begin
        #100;
        if (tx == 1 && busy == 0) $display("Passed: line is high and not busy when idle");
        else $display("Failed: line not idle at start");

        send_byte("U");
        send_byte("D");
        send_byte("L");
        send_byte("R");
        send_byte("W");
        send_byte("X");

        @(negedge clk);
        data = "U";
        start = 1;
        @(negedge clk);
        start = 0;
        #300000;
        if (busy == 1) $display("Passed: busy is high while sending");
        else $display("Failed: busy was low while sending");
        @(negedge clk);
        data = "X";
        start = 1;
        @(negedge clk);
        start = 0;
        wait (busy == 0);
        #2000000;
        if (tx == 1 && busy == 0) $display("Passed: start while busy was ignored");
        else $display("Failed: start while busy was not ignored");

        $display("UART test finished");
        $finish;
    end

endmodule
