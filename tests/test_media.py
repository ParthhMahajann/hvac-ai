"""Media input limits without microphone, provider access or demo DB writes."""
import io
import wave
import pytest
from app.voice import transcribe_wav


@pytest.mark.parametrize('rate,seconds,width', [(16000,21,2),(16000,1,1),(4000,1,2)])
def test_audio_contract(rate,seconds,width):
    data=io.BytesIO()
    with wave.open(data,'wb') as wav:
        wav.setnchannels(1);wav.setsampwidth(width);wav.setframerate(rate)
        wav.writeframes(b'\0'*(rate*seconds*width))
    with pytest.raises(ValueError):transcribe_wav(data.getvalue())


def test_media_routes_role_and_size():
    from app.http_local import LocalAPI
    from app.media import register
    app=LocalAPI('media-tests');app.secret_key='isolated-test'
    register(app,lambda branch,role:(branch,role))
    client=app.test_client()
    with client.session_transaction() as session:session.update(branch='CLT',role='technician')
    assert client.post('/api/media/transcribe',data=b'bad').status_code==403
    with client.session_transaction() as session:session['role']='owner'
    assert client.post('/api/media/transcribe',data=b'bad').status_code==422
