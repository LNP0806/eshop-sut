"""Generate JMeter 5.6.3 .jmx test plans for HW05 (Load, Stress, Spike, Endurance)."""
import os
import xml.sax.saxutils as sax

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "test-plans")


def esc(s: str) -> str:
    return sax.escape(s, {'"': "&quot;"})


def listener_xml(listener_type: str, testname: str) -> str:
    gui_map = {
        "SummaryReport": "SummaryReport",
        "AggregateReport": "StatVisualizer",
        "ViewResultsTree": "ViewResultsFullVisualizer",
        "AggregateGraph": "StatGraphVisualizer",
    }
    guiclass = gui_map[listener_type]
    return f"""        <ResultCollector guiclass="{guiclass}" testclass="ResultCollector" testname="{esc(testname)}" enabled="true">
          <boolProp name="ResultCollector.error_logging">false</boolProp>
          <objProp>
            <name>saveConfig</name>
            <value class="SampleSaveConfiguration">
              <time>true</time>
              <latency>true</latency>
              <timestamp>true</timestamp>
              <success>true</success>
              <label>true</label>
              <code>true</code>
              <message>true</message>
              <threadName>true</threadName>
              <dataType>true</dataType>
              <encoding>false</encoding>
              <assertions>true</assertions>
              <subresults>true</subresults>
              <responseData>false</responseData>
              <samplerData>false</samplerData>
              <xml>false</xml>
              <fieldNames>true</fieldNames>
              <responseHeaders>false</responseHeaders>
              <requestHeaders>false</requestHeaders>
              <responseDataOnError>false</responseDataOnError>
              <saveAssertionResultsFailureMessage>true</saveAssertionResultsFailureMessage>
              <assertionsResultsToSave>0</assertionsResultsToSave>
              <bytes>true</bytes>
              <sentBytes>true</sentBytes>
              <url>true</url>
              <threadCounts>true</threadCounts>
              <idleTime>true</idleTime>
              <connectTime>true</connectTime>
            </value>
          </objProp>
          <stringProp name="filename"></stringProp>
        </ResultCollector>
        <hashTree/>"""


def http_sampler(name: str, method: str, path: str, body: str = "", children_xml: str = "") -> str:
    post_body = ""
    if body:
        post_body = f"""          <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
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
        post_body = """          <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables" enabled="true">
            <collectionProp name="Arguments.arguments"/>
          </elementProp>"""

    return f"""        <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{esc(name)}" enabled="true">
{post_body}
          <stringProp name="HTTPSampler.domain">${{HOST}}</stringProp>
          <stringProp name="HTTPSampler.port">${{PORT}}</stringProp>
          <stringProp name="HTTPSampler.protocol">http</stringProp>
          <stringProp name="HTTPSampler.contentEncoding">UTF-8</stringProp>
          <stringProp name="HTTPSampler.path">{esc(path)}</stringProp>
          <stringProp name="HTTPSampler.method">{method}</stringProp>
          <boolProp name="HTTPSampler.follow_redirects">true</boolProp>
          <boolProp name="HTTPSampler.auto_redirects">false</boolProp>
          <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
          <boolProp name="HTTPSampler.DO_MULTIPART_POST">false</boolProp>
          <stringProp name="HTTPSampler.connect_timeout">5000</stringProp>
          <stringProp name="HTTPSampler.response_timeout">10000</stringProp>
        </HTTPSamplerProxy>
        <hashTree>
{children_xml}
        </hashTree>"""


def auth_header_xml() -> str:
    return """          <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="Auth Header" enabled="true">
            <collectionProp name="HeaderManager.headers">
              <elementProp name="" elementType="Header">
                <stringProp name="Header.name">Authorization</stringProp>
                <stringProp name="Header.value">Bearer ${authToken}</stringProp>
              </elementProp>
            </collectionProp>
          </HeaderManager>
          <hashTree/>"""


def assertion_xml(name: str, field: str, test_type: int, pattern: str) -> str:
    return f"""          <ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="{esc(name)}" enabled="true">
            <collectionProp name="Asserion.test_strings">
              <stringProp name="1">{esc(pattern)}</stringProp>
            </collectionProp>
            <stringProp name="Assertion.custom_message"></stringProp>
            <stringProp name="Assertion.test_field">{field}</stringProp>
            <boolProp name="Assertion.assume_success">false</boolProp>
            <intProp name="Assertion.test_type">{test_type}</intProp>
          </ResponseAssertion>
          <hashTree/>"""


def build_jmx(
    filename: str,
    plan_name: str,
    threads: int,
    ramp_up: int,
    duration: int,
    think_offset: int,
    think_range: int,
    users_csv: str,
    listener_type: str,
    listener_name: str,
) -> None:
    login_children = (
        assertion_xml("Assert HTTP 200", "Assertion.response_code", 8, "200")
        + "\n"
        + assertion_xml("Assert JWT Token", "Assertion.response_data", 16, '"token"')
        + """
          <JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Extract JWT Token" enabled="true">
            <stringProp name="JSONPostProcessor.referenceNames">authToken</stringProp>
            <stringProp name="JSONPostProcessor.jsonPathExprs">$.token</stringProp>
            <stringProp name="JSONPostProcessor.match_numbers">1</stringProp>
            <stringProp name="JSONPostProcessor.defaultValues">NOT_FOUND</stringProp>
          </JSONPostProcessor>
          <hashTree/>"""
    )

    search_children = assertion_xml("Assert HTTP 200", "Assertion.response_code", 8, "200") + "\n" + assertion_xml(
        "Assert JSON Array", "Assertion.response_data", 16, "["
    )
    detail_children = assertion_xml("Assert HTTP 200", "Assertion.response_code", 8, "200") + "\n" + assertion_xml(
        "Assert Product ID", "Assertion.response_data", 16, '"id"'
    )
    cart_children = (
        auth_header_xml()
        + "\n"
        + assertion_xml("Assert HTTP 200", "Assertion.response_code", 8, "200")
        + "\n"
        + assertion_xml("Assert Added to Cart", "Assertion.response_data", 16, "Added to cart")
    )
    checkout_children = (
        auth_header_xml()
        + "\n"
        + assertion_xml("Assert HTTP 200", "Assertion.response_code", 8, "200")
        + "\n"
        + assertion_xml("Assert Order ID", "Assertion.response_data", 16, "orderId")
    )

    s1 = http_sampler(
        "01_Auth_Login",
        "POST",
        "/api/login",
        '{"email":"${email}","password":"${password}"}',
        login_children,
    )
    s2 = http_sampler("02_Read_SearchProducts", "GET", "/api/products?search=${keyword}", "", search_children)
    s3 = http_sampler("03_Read_ProductDetail", "GET", "/api/products/${productId}", "", detail_children)
    s4 = http_sampler(
        "04_Tx_AddToCart",
        "POST",
        "/api/cart",
        '{"id":${productId},"name":"${productName}","price":${price},"quantity":${quantity}}',
        cart_children,
    )
    s5 = http_sampler(
        "05_Tx_Checkout",
        "POST",
        "/api/checkout",
        '{"total_amount":${totalAmount},"shipping_address":"${shipping_address}"}',
        checkout_children,
    )

    jmx = f"""<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="{esc(plan_name)}" enabled="true">
      <stringProp name="TestPlan.comments">HW05 Performance Testing - EShop SUT (MSSV: 23120321)</stringProp>
      <boolProp name="TestPlan.functional_mode">false</boolProp>
      <boolProp name="TestPlan.tearDown_on_shutdown">true</boolProp>
      <boolProp name="TestPlan.serialize_threadgroups">false</boolProp>
      <elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" testclass="Arguments" testname="User Defined Variables" enabled="true">
        <collectionProp name="Arguments.arguments">
          <elementProp name="HOST" elementType="Argument">
            <stringProp name="Argument.name">HOST</stringProp>
            <stringProp name="Argument.value">localhost</stringProp>
            <stringProp name="Argument.metadata">=</stringProp>
          </elementProp>
          <elementProp name="PORT" elementType="Argument">
            <stringProp name="Argument.name">PORT</stringProp>
            <stringProp name="Argument.value">3000</stringProp>
            <stringProp name="Argument.metadata">=</stringProp>
          </elementProp>
        </collectionProp>
      </elementProp>
      <stringProp name="TestPlan.user_define_classpath"></stringProp>
    </TestPlan>
    <hashTree>
      <CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="CSV Users Data" enabled="true">
        <stringProp name="delimiter">,</stringProp>
        <stringProp name="fileEncoding">UTF-8</stringProp>
        <stringProp name="filename">data/{esc(users_csv)}</stringProp>
        <boolProp name="ignoreFirstLine">true</boolProp>
        <boolProp name="quotedData">false</boolProp>
        <boolProp name="recycle">true</boolProp>
        <stringProp name="shareMode">shareMode.all</stringProp>
        <boolProp name="stopThread">false</boolProp>
        <stringProp name="variableNames">email,password,shipping_address</stringProp>
      </CSVDataSet>
      <hashTree/>
      <CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="CSV Products Orders Data" enabled="true">
        <stringProp name="delimiter">,</stringProp>
        <stringProp name="fileEncoding">UTF-8</stringProp>
        <stringProp name="filename">data/products_orders.csv</stringProp>
        <boolProp name="ignoreFirstLine">true</boolProp>
        <boolProp name="quotedData">false</boolProp>
        <boolProp name="recycle">true</boolProp>
        <stringProp name="shareMode">shareMode.all</stringProp>
        <boolProp name="stopThread">false</boolProp>
        <stringProp name="variableNames">keyword,productId,productName,price,quantity,totalAmount</stringProp>
      </CSVDataSet>
      <hashTree/>
      <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="Global JSON Header" enabled="true">
        <collectionProp name="HeaderManager.headers">
          <elementProp name="" elementType="Header">
            <stringProp name="Header.name">Content-Type</stringProp>
            <stringProp name="Header.value">application/json</stringProp>
          </elementProp>
        </collectionProp>
      </HeaderManager>
      <hashTree/>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="{esc(plan_name)} - Thread Group" enabled="true">
        <stringProp name="ThreadGroup.on_sample_error">continue</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller" enabled="true">
          <intProp name="LoopController.loops">-1</intProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">{threads}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">{ramp_up}</stringProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">{duration}</stringProp>
        <stringProp name="ThreadGroup.delay">0</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
      </ThreadGroup>
      <hashTree>
        <UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think Time" enabled="true">
          <stringProp name="ConstantTimer.delay">{think_offset}</stringProp>
          <stringProp name="RandomTimer.range">{think_range}</stringProp>
        </UniformRandomTimer>
        <hashTree/>
{s1}
{s2}
{s3}
        <IfController guiclass="IfControllerPanel" testclass="IfController" testname="If Login Succeeded" enabled="true">
          <stringProp name="IfController.condition">${{__jexl3("${{authToken}}" != "NOT_FOUND")}}</stringProp>
          <boolProp name="IfController.evaluateAll">false</boolProp>
          <boolProp name="IfController.useExpression">true</boolProp>
        </IfController>
        <hashTree>
{s4}
{s5}
        </hashTree>
{listener_xml(listener_type, listener_name)}
      </hashTree>
    </hashTree>
  </hashTree>
</jmeterTestPlan>
"""
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(jmx)
    print(f"Generated: {path}")


if __name__ == "__main__":
    build_jmx(
        "23120321_Load_20261130.jmx",
        "23120321_Load_20261130",
        threads=25,
        ramp_up=30,
        duration=90,
        think_offset=500,
        think_range=1000,
        users_csv="users.csv",
        listener_type="SummaryReport",
        listener_name="Summary Report (Load)",
    )
    build_jmx(
        "23120321_Stress_20261130.jmx",
        "23120321_Stress_20261130",
        threads=120,
        ramp_up=45,
        duration=90,
        think_offset=200,
        think_range=300,
        users_csv="users_stress.csv",
        listener_type="AggregateReport",
        listener_name="Aggregate Report (Stress)",
    )
    build_jmx(
        "23120321_Spike_20261130.jmx",
        "23120321_Spike_20261130",
        threads=150,
        ramp_up=5,
        duration=60,
        think_offset=100,
        think_range=200,
        users_csv="users_stress.csv",
        listener_type="ViewResultsTree",
        listener_name="View Results Tree (Spike)",
    )
    build_jmx(
        "23120321_Endurance_20261130.jmx",
        "23120321_Endurance_20261130",
        threads=25,
        ramp_up=30,
        duration=660,
        think_offset=500,
        think_range=1000,
        users_csv="users.csv",
        listener_type="AggregateGraph",
        listener_name="Aggregate Graph (Endurance)",
    )
