`timescale 1ns/1ps
module model_tb;
    reg [15:0] vdd;
    reg [4:0] trim;
    wire [15:0] ref_mv;
    wire valid;
    integer i, last;
    ics55_bgr_mv #(.SETTLE_NS(100)) dut(vdd,trim,ref_mv,valid);
    initial begin
        vdd=0; trim=23; #1;
        if (valid !== 0) $fatal(1,"power off");
        vdd=3300; #60; vdd=0; #10; vdd=3300; #60;
        if (valid !== 0) $fatal(1,"stale timer");
        #42;
        if (valid !== 1 || ref_mv !== 1201) $fatal(1,"nominal");
        last=0;
        for (i=0; i<32; i=i+1) begin
            trim=i; #1;
            if (valid !== 0) $fatal(1,"trim settling");
            #100;
            if (valid !== 1 || ^ref_mv === 1'bx || ref_mv < last) $fatal(1,"trim transfer");
            last=ref_mv;
        end
        trim='x; #101;
        if (valid !== 0) $fatal(1,"unknown code");
        trim=23; vdd=3601; #101;
        if (valid !== 0) $fatal(1,"overvoltage");
        $display("PASS 32 trim codes, startup, power loss and invalid inputs");
        $finish;
    end
endmodule
