`timescale 1ns / 1ps

module tb_debounce;

    reg clk = 0;
    reg btn = 0;
    wire pulse;

    integer count = 0;

    debounce uut (.clk(clk), .btn(btn), .pulse(pulse));

    always #5 clk = ~clk;

    always @(posedge clk)
        if (pulse) count = count + 1;

    initial begin
        #1000000;

        btn = 1;
        #3000000;
        btn = 0;
        #15000000;
        if (count == 0) $display("Passed: short glitch was ignored");
        else $display("Failed: short glitch gave %0d pulse(s)", count);

        btn = 1; #200000;
        btn = 0; #200000;
        btn = 1; #200000;
        btn = 0; #200000;
        btn = 1;
        #15000000;
        if (count == 1) $display("Passed: bouncy press gave one pulse");
        else $display("Failed: bouncy press gave %0d pulse(s)", count);

        #20000000;
        if (count == 1) $display("Passed: holding the button gave no extra pulses");
        else $display("Failed: holding the button, pulse count = %0d", count);

        btn = 0; #200000;
        btn = 1; #200000;
        btn = 0;
        #15000000;
        if (count == 1) $display("Passed: releasing the button gave no pulse");
        else $display("Failed: releasing the button, pulse count = %0d", count);

        btn = 1;
        #15000000;
        btn = 0;
        #15000000;
        if (count == 2) $display("Passed: second press gave one more pulse");
        else $display("Failed: second press, pulse count = %0d", count);

        $display("Debounce test finished");
        $finish;
    end

endmodule
