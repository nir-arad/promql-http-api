import logging
import pytest
import promql_http_api
import datetime
from requests.exceptions import ConnectTimeout
from promql_http_api import PromqlHttpApi
from promql_http_api.api_response import ApiResponse

PLACEHOLDER_SECRET = 'placeholder-credential'


@pytest.fixture
def dut():
    return PromqlHttpApi('http://localhost:9090')


def test_constructor(dut):
    assert isinstance(dut, PromqlHttpApi)


def test_query(dut):
    time = datetime.datetime.now()
    result = dut.query('up', time)
    assert isinstance(result, promql_http_api.Query)


def test_query_range(dut):
    time = datetime.datetime.now()
    result = dut.query_range('up', time, time, "1m")
    assert isinstance(result, promql_http_api.QueryRange)


def test_format_query(dut):
    result = dut.format_query('up')
    assert isinstance(result, promql_http_api.FormatQuery)


def test_series(dut):
    result = dut.series()
    assert isinstance(result, promql_http_api.Series)


def test_labels(dut):
    result = dut.labels()
    assert isinstance(result, promql_http_api.Labels)


def test_label_values(dut):
    result = dut.label_values('label')
    assert isinstance(result, promql_http_api.LabelValues)


def test_targets(dut):
    result = dut.targets()
    assert isinstance(result, promql_http_api.Targets)


def test_rules(dut):
    result = dut.rules()
    assert isinstance(result, promql_http_api.Rules)


def test_alerts(dut):
    result = dut.alerts()
    assert isinstance(result, promql_http_api.Alerts)


def test_alertmanagers(dut):
    result = dut.alertmanagers()
    assert isinstance(result, promql_http_api.AlertManagers)


def test_config(dut):
    result = dut.config()
    assert isinstance(result, promql_http_api.Config)


def test_flags(dut):
    result = dut.flags()
    assert isinstance(result, promql_http_api.Flags)


def test_runtimeinfo(dut):
    result = dut.runtimeinfo()
    assert isinstance(result, promql_http_api.RuntimeInfo)


def test_buildinfo(dut):
    result = dut.buildinfo()
    assert isinstance(result, promql_http_api.BuildInfo)


@pytest.fixture
def connect_timeout(monkeypatch):
    def get(*args, **kwargs):
        raise ConnectTimeout('connect timed out')
    monkeypatch.setattr(ApiResponse.session, 'get', get)


def test_connect_timeout_omits_header_values(connect_timeout, caplog):
    caplog.set_level(logging.DEBUG)
    api = PromqlHttpApi('http://localhost:9090', headers={'Authorization': 'Bearer ' + PLACEHOLDER_SECRET})
    query = api.query('up', datetime.datetime.now(datetime.timezone.utc))

    with pytest.raises(ConnectTimeout) as caught:
        query(retries=2, timeout=0.1, backoff=2)

    assert PLACEHOLDER_SECRET not in str(caught.value)
    assert 'http://localhost:9090/api/v1/query' in str(caught.value)
    assert PLACEHOLDER_SECRET not in caplog.text
    assert 'Authorization' in caplog.text


def test_connect_timeout_omits_url_userinfo(connect_timeout, caplog):
    caplog.set_level(logging.DEBUG)
    api = PromqlHttpApi(f'http://user:{PLACEHOLDER_SECRET}@localhost:9090')
    query = api.query('up', datetime.datetime.now(datetime.timezone.utc))

    with pytest.raises(ConnectTimeout) as caught:
        query(retries=1, timeout=0.1, backoff=2)

    assert PLACEHOLDER_SECRET not in str(caught.value)
    assert 'localhost:9090' in str(caught.value)
    assert all(PLACEHOLDER_SECRET not in r.getMessage() for r in caplog.records if r.name == 'ApiResponse')
