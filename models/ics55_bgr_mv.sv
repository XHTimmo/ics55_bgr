// Simulation only, TT 27 C transfer table. valid is a testbench status,
// not a physical pin. Power or trim changes restart the settling timer.
`timescale 1ns/1ps
module ics55_bgr_mv #(parameter integer SETTLE_NS = 100000) (
    input wire [15:0] vdd_mv,
    input wire [4:0] trim,
    output reg [15:0] vref_mv,
    output reg valid
);
    reg [15:0] millivolts [0:31];
    integer generation = 0;
    integer settled = -1;
    initial $readmemh("models/tt_mv.hex", millivolts);
    always @(vdd_mv or trim) begin
        generation = generation + 1;
        settled <= #(SETTLE_NS) generation;
    end
    always @* begin
        valid = 0;
        vref_mv = 0;
        if (vdd_mv >= 3000 && vdd_mv <= 3600 && ^trim !== 1'bx && settled == generation) begin
            vref_mv = millivolts[trim];
            valid = 1;
        end
    end
endmodule
