from ..models import OcorrenciaTransp, PerfilOcorrencia
import logging

logger = logging.getLogger(__name__)
class OcorrenciaService:
    @staticmethod
    def criar_ocorrencia(*, banco, empresa, filial, codigo, descricao, finalizadora=False):
        return OcorrenciaTransp.objects.using(banco).create(
            ocor_empr = empresa,
            ocor_fili = filial,
            ocor_codi = codigo,
            ocor_desc = descricao,
            ocor_fina = finalizadora,
        )

    @staticmethod
    def criar_perfil(*, banco, empresa, filial, descricao, ativo=True, ocorrencias=[]):
        unique_ocorrencias = list(set(filter(None, ocorrencias)))
        if not unique_ocorrencias:
            return None

        perfil = PerfilOcorrencia.objects.using(banco).create(
            pfoc_empr = empresa,
            pfoc_fili = filial,
            pfoc_desc = descricao,
            pfoc_ativ = ativo,
        )
        if unique_ocorrencias:
            perfil.ocorrencias.add(*unique_ocorrencias)

        return perfil

    @staticmethod
    def atualizar_perfil(*, banco, empresa, filial, id, descricao, ocorrencias=None):
        if ocorrencias is None:
            ocorrencias = []

        try:
            perfil = PerfilOcorrencia.objects.using(banco).prefetch_related("ocorrencias").get(
                pfoc_empr = empresa,
                pfoc_fili = filial,
                id = id,
            )
        except PerfilOcorrencia.DoesNotExist:
            return None
        perfil.pfoc_desc = descricao
        perfil.save(using=banco)
        unique_ocorrencias = list(set(filter(None, ocorrencias)))
        perfil.ocorrencias.set(unique_ocorrencias)

        return perfil

    @staticmethod
    def perfil_toggle_ativar(*, banco, empresa, filial, id):
        try:
            perfil = PerfilOcorrencia.objects.using(banco).prefetch_related("ocorrencias").get(
                pfoc_empr = empresa,
                pfoc_fili = filial,
                id = id,
            )
        except PerfilOcorrencia.DoesNotExist:
            return None
        perfil.pfoc_ativ = not perfil.pfoc_ativ
        perfil.save(using=banco)
        return perfil

    @staticmethod
    def listar_ocorrencias(*, banco, empresa, filial, ativo=False):
        qs = OcorrenciaTransp.objects.using(banco).filter(
            ocor_empr = empresa,
            ocor_fili = filial
        )
        logger.info(qs)
        if not ativo:
            qs = qs.filter(
                    perfil__pfoc_ativ = ativo
                ).distinct()
            logger.info(qs)
        return qs

    def deletar_ocorrencia(*, banco, empresa, filial, id):
        ocorrencia = OcorrenciaTransp.objects.using(banco).get(
            ocor_empr = empresa,
            ocor_fili = filial,
            id = id
        )
        if ocorrencia:
            ocorrencia.ocor_ativ = False
            ocorrencia.save(using=banco)
        return ocorrencia