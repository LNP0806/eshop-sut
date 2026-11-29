"""
Generalized JMeter .jmx generator for jmeter-perf-testing-agent Skill.
Generates Load (SummaryReport), Stress (AggregateReport), and Spike (ViewResultsTree)
for any REST API endpoint group defined in a JSON spec or default EShop Coupons/Categories flow.
"""
import argparse
import json
import os
import xml.sax.saxutils as sax


def esc(s: str) -> str:
    return sax.escape(str(s), {'"': "&quot;"})


def listener_xml(listener_type: str, testname: str) -> str:
    gui_map = {
        "SummaryReport": "SummaryReport",
        "AggregateReport": "StatVisualizer",
        "ViewResultsTree": "ViewResultsFullVisualizer",
    }
    guiclass = gui_map[listener_type]
    return f"""        <ResultCollector guiclass="{guiclass}" testclass="ResultCollector" testname="{esc(testname)}" enabled="true">
          <boolProp name="ResultCollector.error_logging">false</boolProp>
          <objProp>
            <name>saveConfig</name>
            <value class="SampleSaveConfiguration">
              <time>true</time><latency>true</latency><timestamp>true</timestamp>
              <success>true</success><label>true</label><code>true</code>
              <message>true</message><threadName>true</threadName><dataType>true</dataType>
              <encoding>false</encoding><assertions>true</assertions><subresults>true</subresults>
              <responseData>false</responseData><samplerData>false</samplerData><xml>false</xml>
              <fieldNames>true</fieldNames><responseHeaders>false</responseHeaders><requestHeaders>false</requestHeaders>
              <responseDataOnError>false</responseDataOnError>
              <saveAssertionResultsFailureMessage>true</saveAssertionResultsFailureMessage>
              <assertionsResultsToSave>0</assertionsResultsToSave>
              <bytes>true</bytes><sentBytes>true</sentBytes><url>true</url>
              <threadCounts>true</threadCounts><idleTime>true</idleTime><connectTime>true</connectTime>
            </value>
          </objProp>
          <stringProp name="filename"></stringProp>
        </ResultCollector>
        <hashTree/>"""


def sampler_xml(name: str, method: str, path: str, body: str = "", assert_sub: str = "") -> str:
    if body:
        args_xml = f"""          <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
          <elementProp name="HTTPsampler.Arguments" elementType="Arguments">
            <collectionProp name="Arguments.arguments">
              <elementProp name="" elementType="HTTPArgument">
                <boolProp name="HTTPArgument.always_encode">false</boolProp>
                <stringProp name="Argument.value">{esc(body)}</stringProp>
                <stringProp name="Argument.metadata">=</stringProp>
              </elementProp>
            </collectionProp>
          </elementProp>"""
    else:
        args_xml = """          <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables" enabled="true">
            <collectionProp name="Arguments.arguments"/>
          </elementProp>"""

    sub_xml = ""
    if assert_sub:
        sub_xml = f"""          <ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Assert Body Substring" enabled="true">
            <collectionProp name="Asserion.test_strings">
              <stringProp name="1">{esc(assert_sub)}</stringProp>
            </collectionProp>
            <stringProp name="Assertion.test_field">Assertion.response_data</stringProp>
            <boolProp name="Assertion.assume_success">false</boolProp>
            <intProp name="Assertion.test_type">16</intProp>
          </ResponseAssertion>
          <hashTree/>"""

    return f"""        <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{esc(name)}" enabled="true">
{args_xml}
          <stringProp name="HTTPSampler.domain">${{HOST}}</stringProp>
          <stringProp name="HTTPSampler.port">${{PORT}}</stringProp>
          <stringProp name="HTTPSampler.protocol">http</stringProp>
          <stringProp name="HTTPSampler.contentEncoding">UTF-8</stringProp>
          <stringProp name="HTTPSampler.path">{esc(path)}</stringProp>
          <stringProp name="HTTPSampler.method">{esc(method)}</stringProp>
          <boolProp name="HTTPSampler.follow_redirects">true</boolProp>
          <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
        </HTTPSamplerProxy>
        <hashTree>
          <ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Assert HTTP 200" enabled="true">
            <collectionProp name="Asserion.test_strings">
              <stringProp name="1">200</stringProp>
            </collectionProp>
            <stringProp name="Assertion.test_field">Assertion.response_code</stringProp>
            <boolProp name="Assertion.assume_success">false</boolProp>
            <intProp name="Assertion.test_type">8</intProp>
          </ResponseAssertion>
          <hashTree/>
{sub_xml}
        </hashTree>"""


def main():
    parser = argparse.ArgumentParser(description="Generate Load/Stress/Spike JMX from endpoint spec.")
    parser.add_argument("--student-id", required=True)
    parser.add_argument("--date", required=True, help="YYYYMMDD")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", default="3000")
    parser.add_argument("--spec", help="Optional JSON file with list of {name, method, path, body, assert_sub}")
    parser.add_argument("--out-dir", default=".")
    args = parser.parse_args()

    if args.spec:
        with open(args.spec, "r", encoding="utf-8") as f:
            endpoints = json.load(f)
    else:
        endpoints = [
            {"name": "01_GET_Categories", "method": "GET", "path": "/api/categories", "body": "", "assert_sub": "["},
            {"name": "02_POST_ApplyCoupon", "method": "POST", "path": "/api/apply-coupon", "body": '{"code":"SAVE10","total_amount":500000}', "assert_sub": "final_amount"},
        ]

    samplers_block = "\n".join(
        sampler_xml(e["name"], e["method"], e["path"], e.get("body", ""), e.get("assert_sub", ""))
        for e in endpoints
    )

    scenarios = [
        ("Load", 15, 10, 20, 300, 500, "SummaryReport"),
        ("Stress", 60, 15, 20, 100, 200, "AggregateReport"),
        ("Spike", 80, 3, 15, 50, 100, "ViewResultsTree"),
    ]

    os.makedirs(args.out_dir, exist_ok=True)
    for sc_name, threads, ramp, dur, offset, rng, listener in scenarios:
        fname = f"{args.student_id}_{sc_name}_{args.date}.jmx"
        plan_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="{args.student_id}_{sc_name}_{args.date}" enabled="true">
      <elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" testclass="Arguments" enabled="true">
        <collectionProp name="Arguments.arguments">
          <elementProp name="HOST" elementType="Argument"><stringProp name="Argument.name">HOST</stringProp><stringProp name="Argument.value">{esc(args.host)}</stringProp><stringProp name="Argument.metadata">=</stringProp></elementProp>
          <elementProp name="PORT" elementType="Argument"><stringProp name="Argument.name">PORT</stringProp><stringProp name="Argument.value">{esc(args.port)}</stringProp><stringProp name="Argument.metadata">=</stringProp></elementProp>
        </collectionProp>
      </elementProp>
    </TestPlan>
    <hashTree>
      <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="JSON Header" enabled="true">
        <collectionProp name="HeaderManager.headers">
          <elementProp name="" elementType="Header"><stringProp name="Header.name">Content-Type</stringProp><stringProp name="Header.value">application/json</stringProp></elementProp>
        </collectionProp>
      </HeaderManager>
      <hashTree/>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="{sc_name} Thread Group" enabled="true">
        <stringProp name="ThreadGroup.on_sample_error">continue</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" enabled="true">
          <intProp name="LoopController.loops">-1</intProp><boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">{threads}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">{ramp}</stringProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">{dur}</stringProp>
      </ThreadGroup>
      <hashTree>
        <UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think Time" enabled="true">
          <stringProp name="ConstantTimer.delay">{offset}</stringProp>
          <stringProp name="RandomTimer.range">{rng}</stringProp>
        </UniformRandomTimer>
        <hashTree/>
{samplers_block}
{listener_xml(listener, f"{listener} ({sc_name})")}
      </hashTree>
    </hashTree>
  </hashTree>
</jmeterTestPlan>
"""
        out_path = os.path.join(args.out_dir, fname)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(plan_xml)
        print(f"[SKILL] Generated {out_path}")


if __name__ == "__main__":
    main()
