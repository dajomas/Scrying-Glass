"""Portable campaign bundles; bounded, additive imports and safe media paths."""
import copy
import io
import json
import re
import uuid
import zipfile
import zlib
from .scrying_glass_campaign_background import put as put_idle_background, validate as validate_idle_background
from pathlib import PurePosixPath
from .scrying_glass_json_import import load_import_json
from .scrying_glass_identity_rules import validate_roster_setup_ids
from .scrying_glass_statblock_loading import PrivateEncounterState, load_setup_private
from .scrying_glass_statblock_recovery import prepare_capture
from .scrying_glass_statblock_importing import import_limits, _participants
from .scrying_glass_statblock_state import prepare_private_state
from .scrying_glass_statblock_encounters import PRIVATE_KEY

MEDIA=re.compile(r'/media/[A-Za-z0-9_.-]+')
BACKGROUND_STARTS = re.compile(r'/\*|url\(', re.IGNORECASE)
MANIFEST_LIMIT = 10 * 1024 * 1024
# Images barely compress, so the compressed bundle may be as large as its expanded content;
# the expanded, member and manifest limits bound decompression.
BUNDLE_LIMIT = 100 * 1024 * 1024
EXPANDED_LIMIT = 100 * 1024 * 1024
BUNDLE_IMPORT_ERRORS = (ValueError, KeyError, TypeError, zipfile.BadZipFile, RuntimeError, OSError, zlib.error)
try:
    from lzma import LZMAError
except ImportError:
    pass
else:
    BUNDLE_IMPORT_ERRORS += (LZMAError,)

def rewrite_media_url(value, replace):
    """Rewrite a supported local URL path without scanning its opaque suffix."""
    path = value.split('#', 1)[0].split('?', 1)[0]
    return MEDIA.sub(replace, value, count=1) if MEDIA.fullmatch(path) else value


def rewrite_background_media(value, replace):
    """Scan CSS comments and ordinary url(...) tokens without inspecting suffixes."""
    stripped = value.strip()
    path = stripped.split('#', 1)[0].split('?', 1)[0]
    if MEDIA.fullmatch(path):
        return value.replace(stripped, rewrite_media_url(stripped, replace), 1)
    output = []
    position = 0
    while True:
        match = BACKGROUND_STARTS.search(value, position)
        if match is None:
            output.append(value[position:])
            break
        output.append(value[position:match.start()])
        if match.group(0) == '/*':
            end = value.find('*/', match.end())
            if end < 0:
                output.append(value[match.start():])
                break
            end += 2
            output.append(value[match.start():end])
            position = end
            continue
        cursor = match.end()
        while cursor < len(value) and value[cursor].isspace():
            cursor += 1
        quote = value[cursor] if cursor < len(value) and value[cursor] in ('"', "'") else None
        start = cursor + 1 if quote else cursor
        cursor = start
        terminator = quote or ')'
        while cursor < len(value):
            if value[cursor] == chr(92):
                cursor += 2
            elif value[cursor] == terminator:
                break
            else:
                cursor += 1
        if cursor >= len(value):
            output.append(value[match.start():])
            break
        end_url = cursor
        if quote:
            cursor += 1
            while cursor < len(value) and value[cursor].isspace():
                cursor += 1
            if cursor >= len(value) or value[cursor] != ')':
                end = value.find(')', cursor)
                if end < 0:
                    output.append(value[match.start():])
                    break
                output.append(value[match.start():end+1])
                position = end + 1
                continue
        end = cursor + 1
        url = value[start:end_url]
        core = url.strip()
        rewritten = url.replace(core, rewrite_media_url(core, replace), 1) if core else url
        output.append(value[match.start():start] + rewritten + value[end_url:end])
        position = end
    return ''.join(output)


def walk_media(payload, replace):
    """Collect/rewrite media only in schema-defined image and background fields."""
    result = copy.deepcopy(payload)
    def entities(items):
        for item in items:
            image = item.get('image_url')
            if isinstance(image, str):
                item['image_url'] = rewrite_media_url(image, replace)
    def state(value):
        entities(value.get('monsters', []))
        entities(value.get('characters', []))
        display = value.get('display', {})
        background = display.get('background')
        if isinstance(background, str):
            display['background'] = rewrite_background_media(background, replace)
    entities(result.get('characters', []))
    campaign = result.get('campaign')
    if isinstance(campaign, dict) and isinstance(campaign.get('idle_background'), str):  # SG-TODO-039
        campaign['idle_background'] = rewrite_background_media(campaign['idle_background'], replace)
    for value in result.get('setups', {}).values():
        state(value)
    if 'encounter' in result:
        state(result['encounter'])
    return result


def _reject_private_fields(value):
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            if PRIVATE_KEY in item:
                raise ValueError('Reserved private field in ordinary bundle state')
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)


def _incoming_private(context, payload, setups, encounter):
    """Validate untrusted maps before allocating records; never import authority."""
    if payload['version'] == 1:
        if 'statblocks' in payload:
            raise ValueError('Private content requires bundle version 2')
        return {name: {} for name in setups}, {}
    private = payload.get('statblocks')
    if type(private) is not dict or set(private) != {'setups', 'encounter'}:
        raise ValueError('Invalid private bundle envelope')
    if type(private['setups']) is not dict or set(private['setups']) != set(setups):
        raise ValueError('Private setup collection must match tracker setups')
    limits = import_limits(context)
    def prepare(state, values):
        _participants(state)
        prepared = prepare_private_state(values, {item['id'] for item in state['monsters']}, limits)
        for value in prepared.values():
            value.pop('revision', None)
            value.pop('prepared_at', None)
        return prepared
    return ({name: prepare(state, private['setups'][name]) for name, state in setups.items()},
            prepare(encounter, private['encounter']))


def export_bundle(context):
    campaign=context.active_campaign()
    setups={name:load_setup_private(context.STORAGE,campaign,name) for name in context.STORAGE.list_setups(campaign)}
    encounter=copy.deepcopy(context.STATE)
    private={'setups':{name:prepare_capture(state) for name,state in setups.items()},'encounter':prepare_capture(encounter)}
    # SG-TODO-043: a Campaign insights card shown on the displays is temporary and not exported.
    metadata={key:value for key,value in context.read_campaigns()['campaigns'][campaign].items() if key not in ('display_insight','display_insight_title')}
    payload={'format':'scrying-glass-campaign','version':1,'campaign':metadata,'characters':context.STORAGE.load_characters(campaign) or [],'setups':{name:dict(state) for name,state in setups.items()},'encounter':dict(encounter)}
    try:  # SG-TODO-046; older versions ignore it
        from python.scrying_glass_setup_display_names import display_names as typed_names
        typed=typed_names(context.STORAGE,campaign)
    except Exception:
        typed={}
    if typed: payload['setup_display_names']=typed
    if private['encounter'] or any(private['setups'].values()):
        payload.update(version=2,statblocks=private)
    media=set()
    def collect(match): media.add(match[0]);return match[0]
    walk_media(payload,collect)
    manifest=json.dumps(payload,ensure_ascii=False,indent=2).encode()
    if len(manifest)>MANIFEST_LIMIT: raise context.HTTPException(413,'Aggregate campaign manifest including private content exceeds 10 MiB')
    if len(media)>999: raise context.HTTPException(413,'Too many media files')
    output=io.BytesIO();total=len(manifest)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as bundle:
        bundle.writestr('campaign.json',manifest)
        for url in sorted(media):
            name=url.removeprefix('/media/');path=(context.UPLOAD_DIR/name).resolve()
            if path.parent!=context.UPLOAD_DIR.resolve() or not path.is_file(): raise context.HTTPException(409,'Missing/unsafe media: '+name)
            size = path.stat().st_size
            if size == 0:
                raise context.HTTPException(409, 'Empty media: ' + name)
            total+=size
            if total>EXPANDED_LIMIT: raise context.HTTPException(413,'Expanded bundle exceeds 100 MiB')
            bundle.writestr('media/'+name,path.read_bytes())
    if output.tell()>BUNDLE_LIMIT: raise context.HTTPException(413,'Compressed bundle exceeds 100 MiB')
    return output.getvalue()


def validate_storage_integers(payload):
    """Reject JSON integers SQLite cannot persist before creating any records."""
    pending = [payload]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
        elif type(value) is int and not -(2 ** 63) <= value <= 2 ** 63 - 1:
            raise ValueError('Integer outside the signed 64-bit storage range')


def import_bundle(context,raw):
    if len(raw)>BUNDLE_LIMIT: raise context.HTTPException(413,'Bundle exceeds 100 MiB')
    if not context.STORAGE.connection.in_transaction:
        raise RuntimeError('Campaign bundle import requires a protected outer transaction')
    written=[]
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as bundle:
            entries=bundle.infolist();names=[m.filename for m in entries]
            if len(entries)>1000 or sum(m.file_size for m in entries)>EXPANDED_LIMIT: raise ValueError('Expansion limit exceeded')
            if len(set(names))!=len(names): raise ValueError('Duplicate members')
            if 'campaign.json' not in names or bundle.getinfo('campaign.json').file_size>MANIFEST_LIMIT: raise ValueError('Missing/oversized aggregate manifest')
            for member in entries:
                p=PurePosixPath(member.filename)
                if member.is_dir() or member.filename != member.orig_filename or member.filename != p.as_posix():
                    raise ValueError('Bundle members must use canonical file paths')
                if member.filename!='campaign.json' and (len(p.parts)!=2 or p.parts[0]!='media' or p.name in ('.','..') or chr(92) in member.filename): raise ValueError('Unsafe member path')
                if member.filename != 'campaign.json' and member.file_size == 0:
                    raise ValueError('Media files must not be empty')
            payload=load_import_json(bundle.read('campaign.json'))
            if not isinstance(payload,dict) or payload.get('format')!='scrying-glass-campaign' or type(payload.get('version')) is not int or payload['version'] not in (1,2): raise ValueError('Unsupported bundle format')
            validate_storage_integers(payload)
            metadata=payload['campaign'];name=metadata['name'];description=metadata.get('description','')
            if not isinstance(name,str) or not 1<=len(name)<=100 or not isinstance(description,str) or len(description)>2000: raise ValueError('Invalid campaign metadata')
            name = name.strip()
            if not name:
                raise ValueError('Campaign name must contain non-whitespace characters')
            idle_background = validate_idle_background(metadata.get('idle_background'))  # SG-TODO-039
            setups=payload['setups']
            if not isinstance(setups,dict) or not 1<=len(setups)<=200: raise ValueError('Invalid setup collection')
            _reject_private_fields({'setups':setups,'characters':payload['characters'],'encounter':payload['encounter']})
            validated={}
            for key,state in setups.items():
                if context.setup_slug(key)!=key: raise ValueError('Invalid setup name')
                if payload['version']==2: _participants(state)
                validated[key]=context.normalize_state(state)
                if validated[key]['characters']: raise ValueError('Setup contains characters')
            typed=payload.get('setup_display_names',{})  # SG-TODO-046
            if not isinstance(typed,dict) or any(key not in validated or not isinstance(value,str) or len(value)>200 for key,value in typed.items()):
                raise ValueError('Invalid setup display names')
            characters=context.normalize_state({'characters':payload['characters']})['characters']
            if payload['version']==2: _participants(payload['encounter'])
            encounter=context.normalize_state(payload['encounter'])
            private_setups,private_encounter=_incoming_private(context,payload,validated,encounter)
            validate_roster_setup_ids(characters, validated)
            reference = encounter.get('active_setup')
            replaced_name = reference['name'] if reference else None
            if reference and replaced_name not in validated: raise ValueError('Runtime references absent setup')
            retained_setups = {key:state for key,state in validated.items() if key!=replaced_name}
            validate_roster_setup_ids(encounter['characters'],retained_setups,label='Encounter roster')
            mapping={};staged=[]
            for member in entries:
                if member.filename=='campaign.json': continue
                old=PurePosixPath(member.filename).name;suffix=PurePosixPath(old).suffix.lower()
                if suffix not in ('.png','.jpg','.jpeg','.gif','.webp','.avif','.bmp'): raise ValueError('Unsupported media format')
                new=uuid.uuid4().hex+suffix;mapping['/media/'+old]='/media/'+new
                staged.append((context.UPLOAD_DIR/new,bundle.read(member)))
            def rewrite(match):
                if match[0] not in mapping: raise ValueError('Missing referenced media')
                return mapping[match[0]]
            rewritten=walk_media({'campaign':{'idle_background':idle_background} if idle_background else {},
                                  'setups':validated,'characters':characters,'encounter':encounter},rewrite)
            validated=rewritten['setups'];characters=rewritten['characters'];encounter=rewritten['encounter']
            idle_background=rewritten['campaign'].get('idle_background')
            base=name;i=2
            while context.STORAGE.campaign_name_exists(name):
                suffix=f' (import {i})';name=base[:100-len(suffix)]+suffix;i+=1
            campaign=context.STORAGE.create_campaign(name,description,context.now_iso())
            if idle_background:
                put_idle_background(context,campaign,idle_background)
            context.STORAGE.save_characters(campaign,characters)
            from .scrying_glass_statblock_save_as import save_new_setup
            for key,state in validated.items():
                state['active_setup']=None
                save_new_setup(context.STORAGE,campaign,key,PrivateEncounterState(state,private_setups[key]))
                if key in typed:
                    from python.scrying_glass_setup_display_names import set_display_name
                    set_display_name(context.STORAGE,campaign,key,typed[key])
            if encounter['active_setup']:
                encounter['active_setup']={'campaign_id':str(campaign),'name':replaced_name}
            checkpoint=context.features.store.save_snapshot(campaign,PrivateEncounterState(encounter,private_encounter),'checkpoint','Imported encounter')
            for path,data in staged:
                context._bundle_files.append(path)
                written.append(path)
                path.write_bytes(data)
            return {'campaign_id':str(campaign),'name':name,'checkpoint_id':checkpoint}
    except BUNDLE_IMPORT_ERRORS as exc:
        for path in written:
            try: path.unlink(missing_ok=True)
            except OSError: pass
        raise context.HTTPException(422,'Invalid campaign bundle: '+str(exc)) from exc
